# Uso da API REST

URL-base local: `http://127.0.0.1:8000/api/v1/`. Swagger: `/api/v1/docs/`. Schema: `/api/v1/schema/`. As rotas de recursos não têm barra final; use exatamente os caminhos do contrato original.

## Autenticação

A API usa cookies de sessão do Django. Para testar, faça login pela interface e abra Swagger no mesmo navegador, ou use um cliente HTTP com persistência de cookies. Antes de um POST público, consulte `GET /api/v1/csrf`, guarde o cookie e envie o token retornado como `X-CSRFToken`. Após login, obtenha novamente o token, pois o Django o rotaciona.

Exemplo em PowerShell com `Invoke-RestMethod` e sessão persistente:

```powershell
$base = 'http://127.0.0.1:8000/api/v1'
$token = (Invoke-RestMethod "$base/csrf" -SessionVariable sessao).csrfToken
$cred = @{email='demo@example.com';password=(Read-Host 'Senha de teste')} | ConvertTo-Json
Invoke-RestMethod "$base/auth/login" -Method Post -WebSession $sessao -Headers @{'X-CSRFToken'=$token} -ContentType 'application/json' -Body $cred
$token = (Invoke-RestMethod "$base/csrf" -WebSession $sessao).csrfToken
$treino = Invoke-RestMethod "$base/workouts" -Method Post -WebSession $sessao -Headers @{'X-CSRFToken'=$token} -ContentType 'application/json' -Body '{"name":"Treino API"}'
Invoke-RestMethod "$base/workouts?limit=20&offset=0" -WebSession $sessao
```

## Fluxo funcional

| Método | Rota relativa | Corpo ou filtros |
|---|---|---|
| POST | `users` | `email`, `name`, `password` |
| POST | `auth/login` | `email`, `password` |
| POST | `auth/logout` | Sem corpo |
| GET/POST | `exercises` | `q`, `origin`, `limit`, `offset`; corpo `name`, `description`, `muscle_group`, `equipment` |
| GET/PATCH/DELETE | `exercises/{id}` | Dados editáveis apenas para exercícios próprios |
| GET | `external/exercises` | `q`, `limit`, `offset`; `stale` indica cópia desatualizada |
| GET/POST | `workouts` | `q`; corpo `name` |
| GET/PATCH/DELETE | `workouts/{id}` | `name` |
| POST | `workouts/{id}/exercises` | `exercise_id`, `position` |
| DELETE | `workouts/{id}/exercises/{item}` | Sem corpo |
| GET/POST | `workout-sessions` | `from`, `to`, `status`, `workout_id`; corpo `workout_id` |
| GET | `workout-sessions/{id}` | Sessão própria |
| POST | `workout-sessions/{id}/exercises` | `exercise_id`, `position`, `workout_exercise_id` opcional |
| POST | `workout-sessions/{id}/exercises/{item}/sets` | `number`, `repetitions`, `load_kg` |
| PATCH | `workout-sessions/{id}/exercises/{item}/sets/{set_id}` | Campos da série |
| POST | `workout-sessions/{id}/finish` | `{}` |
| GET | `workout-sessions/{id}/summary` | Resumo de sessão concluída |
| GET | `search` | `q` |
| GET | `progress` | `exercise_id`, `from`, `to` |
| GET | `reports/summary` | `from`, `to` |
| GET/POST | `admin/exercises` | Catálogo geral (administrador) |
| GET/PATCH/DELETE | `admin/exercises/{id}` | Catálogo geral (administrador) |
| GET | `admin/users` | `q`, `limit`, `offset` |
| GET/PATCH | `admin/users/{id}` | `name`, `active` (somente contas comuns editáveis) |

Datas ISO 8601 (`AAAA-MM-DD` nos filtros), JSON e paginação no formato `count`, `next`, `previous`, `results`. O acesso sem autenticação retorna 401; CSRF e ausência de permissão administrativa retornam 403; recurso de outro usuário retorna 404; conflitos de dependência ou estado retornam 409; falhas externas sem cache retornam 503. Dados inválidos retornam 400. O erro CSRF da API é JSON. Veja exemplos de payload e resumo no [contrato original](contrato-api-rest.md).
