from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from django.utils.decorators import method_decorator
from django.db.models import Q
from rest_framework import status
from rest_framework.views import APIView, exception_handler
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, BasePermission
from rest_framework.pagination import LimitOffsetPagination
from rest_framework.exceptions import APIException, NotAuthenticated
from rest_framework.throttling import AnonRateThrottle
from drf_spectacular.utils import OpenApiParameter
from drf_spectacular.utils import extend_schema, OpenApiResponse, inline_serializer
from accounts.models import Usuario
from accounts.permissions import is_administrator
from exercises.models import Exercicio
from exercises.services import disponiveis, buscar
from workouts.models import Treino, SessaoTreino
from workouts import services as w
from reports.services import periodo, consolidado, evolucao
from integrations.services import atualizar_catalogo, CatalogoIndisponivel
from . import serializers as z


from rest_framework import serializers


def colecao(nome, serializer, externo=False):
    campos = {"count": serializers.IntegerField(), "next": serializers.CharField(allow_null=True), "previous": serializers.CharField(allow_null=True), "results": serializer(many=True)}
    if externo:
        campos["stale"] = serializers.BooleanField()
    return inline_serializer(name=nome, fields=campos)


PAGINACAO = [OpenApiParameter("limit", int), OpenApiParameter("offset", int)]
BUSCA = OpenApiParameter("q", str)
DATAS = [OpenApiParameter("from", str), OpenApiParameter("to", str)]


class Conflito(APIException):
    status_code = 409
    default_code = 'conflict'


class Indisponivel(APIException):
    status_code = 503
    default_code = 'external_unavailable'


def erros(exc, context):
    if isinstance(exc, w.Conflito):
        exc = Conflito(str(exc))
    if isinstance(exc, (ProtectedError, IntegrityError)):
        exc = Conflito('Operação incompatível com registros existentes.')
    if isinstance(exc, ValidationError):
        from rest_framework.exceptions import ValidationError as DRFValidation
        exc = DRFValidation(exc.message_dict if hasattr(exc, 'message_dict') else exc.messages)
    r = exception_handler(exc, context)
    if r is not None:
        if isinstance(exc, NotAuthenticated):
            r.status_code = 401
        r.data = {'error': {'code': str(getattr(exc, 'default_code', 'error')), 'message': 'Não foi possível concluir a operação.', 'details': r.data}}
    return r


class Paginacao(LimitOffsetPagination):
    default_limit = 20
    max_limit = 100


def paginar(request, qs, serializador):
    p = Paginacao()
    itens = p.paginate_queryset(qs, request)
    return p.get_paginated_response(serializador(itens, many=True).data)


def entrada(cls, request, partial=False):
    form = cls(data=request.data, partial=partial)
    form.is_valid(raise_exception=True)
    return form.validated_data


class AuthThrottle(AnonRateThrottle):
    scope = "auth"


class Administrador(BasePermission):
    def has_permission(self, request, view):
        return is_administrator(request.user)


@method_decorator(csrf_protect, name='dispatch')
class Cadastro(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [AuthThrottle]
    @extend_schema(request=z.CadastroSerializer, responses={201: z.UsuarioSerializer})
    def post(self, request):
        d = entrada(z.CadastroSerializer, request)
        email = d['email'].strip().lower()
        if Usuario.objects.filter(email__iexact=email).exists():
            raise Conflito('E-mail já cadastrado.')
        obj = Usuario(email=email, nome=d['name'])
        validate_password(d['password'], obj)
        with transaction.atomic():
            obj = Usuario.objects.create_user(email=email, nome=d['name'], password=d['password'])
        return Response(z.UsuarioSerializer(obj).data, status=201)


@method_decorator(csrf_protect, name='dispatch')
class Login(APIView):
    permission_classes = [AllowAny]
    throttle_classes = Cadastro.throttle_classes
    @extend_schema(request=z.LoginSerializer, responses={200: z.UsuarioSerializer})
    def post(self, request):
        d = entrada(z.LoginSerializer, request)
        user = authenticate(request, email=d['email'], password=d['password'])
        if not user:
            candidato = Usuario.objects.filter(email__iexact=d['email']).first()
            if candidato and not candidato.is_active and candidato.check_password(d['password']):
                return Response({'error': {'code': 'inactive', 'message': 'Conta inativa.'}}, status=403)
            return Response({'error': {'code': 'invalid_credentials', 'message': 'Credenciais inválidas.'}}, status=401)
        login(request, user)
        return Response(z.UsuarioSerializer(user).data)


class Logout(APIView):
    @extend_schema(request=None, responses={204: None})
    def post(self, request):
        logout(request)
        return Response(status=204)


@method_decorator(ensure_csrf_cookie, name='dispatch')
class Csrf(APIView):
    permission_classes = [AllowAny]
    @extend_schema(responses={200: OpenApiResponse(description='Cookie csrftoken')})
    def get(self, request):
        from django.middleware.csrf import get_token
        return Response({'csrfToken': get_token(request)})


class Exercicios(APIView):
    geral = False
    def queryset(self, request):
        return Exercicio.objects.filter(origem='geral') if self.geral else disponiveis(request.user)
    def editaveis(self, request):
        return self.queryset(request) if self.geral else self.queryset(request).filter(origem='pessoal', usuario=request.user)
    @extend_schema(operation_id="exercises_list", parameters=PAGINACAO + [BUSCA, OpenApiParameter("origin", str)], responses=colecao("ExerciciosPaginados", z.ExercicioSerializer))
    def get(self, request, pk=None):
        qs = self.queryset(request)
        if pk is not None:
            return Response(z.ExercicioSerializer(get_object_or_404(qs, pk=pk)).data)
        origem = request.query_params.get('origin')
        if origem:
            if origem not in Exercicio.Origem.values:
                raise ValidationError('Origem inválida.')
            qs = qs.filter(origem=origem)
        return paginar(request, buscar(qs, request.query_params.get('q', '')[:200]), z.ExercicioSerializer)
    @extend_schema(request=z.ExercicioSerializer, responses={201: z.ExercicioSerializer})
    def post(self, request):
        d = entrada(z.ExercicioSerializer, request)
        obj = w.salvar(Exercicio(**d, origem='geral' if self.geral else 'pessoal', usuario=None if self.geral else request.user))
        return Response(z.ExercicioSerializer(obj).data, status=201)
    @extend_schema(request=z.ExercicioSerializer, responses=z.ExercicioSerializer)
    def patch(self, request, pk):
        obj = get_object_or_404(self.editaveis(request), pk=pk)
        for k,v in entrada(z.ExercicioSerializer, request, True).items():
            setattr(obj,k,v)
        w.salvar(obj)
        return Response(z.ExercicioSerializer(obj).data)
    @extend_schema(responses={204: None})
    def delete(self, request, pk):
        get_object_or_404(self.editaveis(request), pk=pk).delete()
        return Response(status=204)


class CatalogoGeral(Exercicios):
    geral = True
    permission_classes = [Administrador]

    @extend_schema(operation_id="admin_exercises_list", parameters=PAGINACAO + [BUSCA], responses=colecao("CatalogoGeralPaginado", z.ExercicioSerializer))
    def get(self, request, pk=None):
        return super().get(request, pk)


class Externo(APIView):
    @extend_schema(parameters=PAGINACAO + [BUSCA], responses=colecao("ExternosPaginados", z.ExercicioSerializer, True))
    def get(self, request):
        try:
            estado = atualizar_catalogo()
        except CatalogoIndisponivel:
            raise Indisponivel('wger sem catálogo local disponível.')
        resposta = paginar(request, buscar(Exercicio.objects.filter(origem='wger'), request.query_params.get('q','')[:200]), z.ExercicioSerializer)
        resposta.data['stale'] = estado['desatualizado']
        return resposta


class Treinos(APIView):
    @extend_schema(operation_id="workouts_list", parameters=PAGINACAO + [BUSCA], responses=colecao("TreinosPaginados", z.TreinoSerializer))
    def get(self, request, pk=None):
        if pk is not None:
            return Response(z.TreinoSerializer(w.treino_proprio(request.user,pk)).data)
        return paginar(request, Treino.objects.filter(usuario=request.user, nome__icontains=request.query_params.get('q','')[:200]), z.TreinoSerializer)
    @extend_schema(request=z.TreinoSerializer, responses={201:z.TreinoSerializer})
    def post(self,request):
        obj=w.salvar(Treino(usuario=request.user, **entrada(z.TreinoSerializer,request)))
        return Response(z.TreinoSerializer(obj).data,status=201)
    @extend_schema(request=z.TreinoSerializer,responses=z.TreinoSerializer)
    def patch(self,request,pk):
        obj=w.treino_proprio(request.user,pk)
        for k,v in entrada(z.TreinoSerializer,request,True).items():setattr(obj,k,v)
        w.salvar(obj)
        return Response(z.TreinoSerializer(obj).data)
    @extend_schema(responses={204:None})
    def delete(self,request,pk):
        w.treino_proprio(request.user,pk).delete()
        return Response(status=204)


class TreinoItens(APIView):
    @extend_schema(request=z.AdicionarSerializer,responses={201:z.TreinoExercicioSerializer})
    def post(self,request,pk):
        d=entrada(z.AdicionarSerializer,request)
        obj=w.adicionar_ao_treino(request.user,pk,d['exercise_id'],d['position'])
        return Response(z.TreinoExercicioSerializer(obj).data,status=201)
    @extend_schema(responses={204:None})
    def delete(self,request,pk,item):
        get_object_or_404(w.treino_proprio(request.user,pk).exercicios,pk=item).delete()
        return Response(status=204)


class Sessoes(APIView):
    @extend_schema(operation_id="workout_sessions_list", parameters=PAGINACAO + DATAS + [OpenApiParameter("status", str), OpenApiParameter("workout_id", int)], responses=colecao("SessoesPaginadas", z.SessaoSerializer))
    def get(self,request,pk=None):
        if pk is not None:
            return Response(z.SessaoSerializer(w.sessao_propria(request.user,pk)).data)
        qs,_,_=periodo(request.user,request.query_params,False)
        estado=request.query_params.get('status')
        treino=request.query_params.get('workout_id')
        if estado:
            if estado not in SessaoTreino.Status.values:raise ValidationError('Estado inválido.')
            qs=qs.filter(status=estado)
        if treino:
            try: qs=qs.filter(treino_id=int(treino))
            except ValueError:raise ValidationError('Treino inválido.')
        return paginar(request,qs,z.SessaoSerializer)
    @extend_schema(request=z.IniciarSerializer,responses={201:z.SessaoSerializer})
    def post(self,request):
        obj=w.iniciar(request.user,entrada(z.IniciarSerializer,request)['workout_id'])
        return Response(z.SessaoSerializer(obj).data,status=201)


class SessaoItens(APIView):
    @extend_schema(request=z.AdicionarSessaoSerializer,responses={201:z.SessaoExercicioSerializer})
    def post(self,request,pk):
        d=entrada(z.AdicionarSessaoSerializer,request)
        obj=w.adicionar_exercicio(request.user,pk,d['exercise_id'],d['position'],d.get('workout_exercise_id'))
        return Response(z.SessaoExercicioSerializer(obj).data,status=201)


class Series(APIView):
    @extend_schema(request=z.SerieSerializer,responses={201:z.SerieSerializer})
    def post(self,request,pk,item):
        obj=w.registrar_serie(request.user,pk,item,entrada(z.SerieSerializer,request))
        return Response(z.SerieSerializer(obj).data,status=201)
    @extend_schema(request=z.SerieSerializer,responses=z.SerieSerializer)
    def patch(self,request,pk,item,serie_id):
        obj=w.registrar_serie(request.user,pk,item,entrada(z.SerieSerializer,request,True),serie_id)
        return Response(z.SerieSerializer(obj).data)


class Finalizar(APIView):
    @extend_schema(request=None,responses={200:OpenApiResponse(description='Sessão e resumo consolidado')})
    def post(self,request,pk):
        obj,resumo=w.finalizar(request.user,pk)
        return Response({**z.SessaoSerializer(obj).data,'summary':resumo})


class Resumo(APIView):
    @extend_schema(responses={200:OpenApiResponse(description='Resumo da sessão concluída')})
    def get(self,request,pk):
        return Response(w.resumo(w.sessao_propria(request.user,pk)))


class Busca(APIView):
    @extend_schema(parameters=[BUSCA], responses={200:OpenApiResponse(description='Treinos e exercícios acessíveis')})
    def get(self,request):
        q=request.query_params.get('q','').strip()[:200]
        if not q:raise ValidationError('Informe um termo de busca.')
        return Response({'workouts':z.TreinoSerializer(Treino.objects.filter(usuario=request.user,nome__icontains=q)[:100],many=True).data,'exercises':z.ExercicioSerializer(buscar(disponiveis(request.user),q)[:100],many=True).data})


class Progresso(APIView):
    @extend_schema(parameters=DATAS + [OpenApiParameter("exercise_id", int, required=True)], responses={200:OpenApiResponse(description='Pontos de evolução')})
    def get(self,request):
        try:pk=int(request.query_params.get('exercise_id',''))
        except ValueError:raise ValidationError('Informe exercise_id válido.')
        return Response(evolucao(request.user,get_object_or_404(disponiveis(request.user),pk=pk),request.query_params))


class Relatorio(APIView):
    @extend_schema(parameters=DATAS, responses={200:OpenApiResponse(description='Indicadores consolidados por período')})
    def get(self,request):return Response(consolidado(request.user,request.query_params))


class ContasAdmin(APIView):
    permission_classes=[Administrador]
    @extend_schema(operation_id="admin_users_list", parameters=PAGINACAO + [BUSCA], responses=colecao("UsuariosPaginados", z.UsuarioSerializer))
    def get(self,request,pk=None):
        if pk is not None:return Response(z.UsuarioSerializer(get_object_or_404(Usuario,pk=pk)).data)
        q=request.query_params.get('q','')[:200]
        return paginar(request,Usuario.objects.filter(Q(nome__icontains=q)|Q(email__icontains=q)),z.UsuarioSerializer)
    @extend_schema(request=z.ContaAdminSerializer,responses=z.UsuarioSerializer)
    def patch(self,request,pk):
        obj=get_object_or_404(Usuario,pk=pk,perfil='usuario',is_staff=False,is_superuser=False)
        for k,v in entrada(z.ContaAdminSerializer,request,True).items():setattr(obj,k,v)
        w.salvar(obj)
        return Response(z.UsuarioSerializer(obj).data)


class ExercicioDetalhe(Exercicios):
    @extend_schema(responses=z.ExercicioSerializer)
    def get(self, request, pk):
        return super().get(request, pk)


class CatalogoDetalhe(CatalogoGeral):
    @extend_schema(responses=z.ExercicioSerializer)
    def get(self, request, pk):
        return super().get(request, pk)


class TreinoDetalhe(Treinos):
    @extend_schema(responses=z.TreinoSerializer)
    def get(self, request, pk):
        return super().get(request, pk)


class SessaoDetalhe(Sessoes):
    @extend_schema(responses=z.SessaoSerializer)
    def get(self, request, pk):
        return super().get(request, pk)


class ContaDetalhe(ContasAdmin):
    @extend_schema(responses=z.UsuarioSerializer)
    def get(self, request, pk):
        return super().get(request, pk)
