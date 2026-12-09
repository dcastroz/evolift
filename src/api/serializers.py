from rest_framework import serializers as s
from accounts.models import Usuario
from exercises.models import Exercicio
from workouts.models import Treino, TreinoExercicio, SessaoTreino, SessaoExercicio, Serie


class UsuarioSerializer(s.ModelSerializer):
    name = s.CharField(source='nome', max_length=150, read_only=True)
    role = s.CharField(source='perfil', read_only=True)
    active = s.BooleanField(source='is_active', read_only=True)
    created_at = s.DateTimeField(source='date_joined', read_only=True)

    class Meta:
        model = Usuario
        fields = ('id', 'email', 'name', 'role', 'active', 'created_at')


class CadastroSerializer(s.Serializer):
    email = s.EmailField()
    name = s.CharField(max_length=150)
    password = s.CharField(write_only=True, trim_whitespace=False, max_length=128)


class LoginSerializer(s.Serializer):
    email = s.EmailField()
    password = s.CharField(write_only=True, trim_whitespace=False, max_length=128)


class ExercicioSerializer(s.ModelSerializer):
    name = s.CharField(source='nome', max_length=200)
    description = s.CharField(source='descricao', allow_blank=True, required=False)
    muscle_group = s.CharField(source='grupo_muscular', max_length=100)
    equipment = s.CharField(source='equipamento', max_length=100, allow_blank=True, required=False)
    origin = s.CharField(source='origem', read_only=True)
    user_id = s.IntegerField(source='usuario_id', read_only=True)
    external_id = s.IntegerField(source='id_externo', read_only=True)
    license = s.CharField(source='licenca_origem', read_only=True)
    license_url = s.CharField(source='url_licenca', read_only=True)
    author = s.CharField(source='autor_origem', read_only=True)

    class Meta:
        model = Exercicio
        fields = ('id', 'name', 'description', 'muscle_group', 'equipment', 'origin', 'user_id', 'external_id', 'license', 'license_url', 'author')


class TreinoExercicioSerializer(s.ModelSerializer):
    workout_id = s.IntegerField(source='treino_id', read_only=True)
    exercise_id = s.IntegerField(source='exercicio_id', read_only=True)
    position = s.IntegerField(source='posicao', read_only=True)
    class Meta:
        model = TreinoExercicio
        fields = ('id', 'workout_id', 'exercise_id', 'position')


class TreinoSerializer(s.ModelSerializer):
    name = s.CharField(source='nome', max_length=150)
    exercises = TreinoExercicioSerializer(source='exercicios', many=True, read_only=True)
    created_at = s.DateTimeField(source='criado_em', read_only=True)
    class Meta:
        model = Treino
        fields = ('id', 'name', 'exercises', 'created_at')


class AdicionarSerializer(s.Serializer):
    exercise_id = s.IntegerField(min_value=1)
    position = s.IntegerField(min_value=1, max_value=2147483647)


class AdicionarSessaoSerializer(AdicionarSerializer):
    workout_exercise_id = s.IntegerField(min_value=1, required=False, allow_null=True)


class IniciarSerializer(s.Serializer):
    workout_id = s.IntegerField(min_value=1)


class SerieSerializer(s.ModelSerializer):
    number = s.IntegerField(source='numero', min_value=1, max_value=2147483647)
    repetitions = s.IntegerField(source='repeticoes', min_value=1, max_value=2147483647)
    load_kg = s.DecimalField(source='carga_kg', max_digits=7, decimal_places=2, min_value=0, coerce_to_string=False)
    class Meta:
        model = Serie
        fields = ('id', 'number', 'repetitions', 'load_kg')


class SessaoExercicioSerializer(s.ModelSerializer):
    exercise_id = s.IntegerField(source='exercicio_id', read_only=True)
    position = s.IntegerField(source='posicao', read_only=True)
    sets = SerieSerializer(source='series', many=True, read_only=True)
    class Meta:
        model = SessaoExercicio
        fields = ('id', 'exercise_id', 'position', 'sets')


class SessaoSerializer(s.ModelSerializer):
    workout_id = s.IntegerField(source='treino_id', read_only=True)
    started_at = s.DateTimeField(source='iniciado_em', read_only=True)
    finished_at = s.DateTimeField(source='finalizado_em', read_only=True)
    exercises = SessaoExercicioSerializer(source='exercicios', many=True, read_only=True)
    class Meta:
        model = SessaoTreino
        fields = ('id', 'workout_id', 'started_at', 'finished_at', 'status', 'exercises')


class ContaAdminSerializer(s.Serializer):
    name = s.CharField(source='nome', max_length=150, required=False)
    active = s.BooleanField(source='is_active', required=False)
