from secrets import token_urlsafe

from django.utils.cache import add_never_cache_headers


class SecurityHeadersMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.csp_nonce = token_urlsafe(24)
        response = self.get_response(request)
        swagger = request.path == "/api/v1/docs/"
        admin = request.path.startswith("/admin/")
        api = request.path.startswith("/api/v1/")
        script = "'self'"
        style = "'self'"
        image = "'self' data:"
        if swagger:
            script += f" 'nonce-{request.csp_nonce}' https://cdn.jsdelivr.net"
            style += " 'unsafe-inline' https://cdn.jsdelivr.net"
            image += " https://cdn.jsdelivr.net"
        elif admin or api:
            # Os componentes administrativos e REST utilizam estilos inline.
            style += " 'unsafe-inline'"

        response.headers["Content-Security-Policy"] = "; ".join([
            "default-src 'self'",
            f"script-src {script}",
            f"style-src {style}",
            f"img-src {image}",
            "font-src 'self' data:",
            "connect-src 'self'",
            "object-src 'none'",
            "base-uri 'self'",
            "frame-ancestors 'none'",
            "form-action 'self'",
        ])
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
        # Swagger carrega bibliotecas de um CDN e não exige isolamento cross-origin.
        if not swagger:
            response.headers["Cross-Origin-Embedder-Policy"] = "require-corp"
        response.headers["X-Content-Type-Options"] = "nosniff"
        if not request.path.startswith("/static/"):
            add_never_cache_headers(response)
        return response
