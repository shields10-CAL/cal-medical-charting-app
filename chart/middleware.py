class PrivateChartHeaders:
    def __init__(self,get_response): self.get_response=get_response
    def __call__(self,request):
        response=self.get_response(request)
        if not request.path.startswith("/static/"):
            response["Cache-Control"]="no-store"
            response["Content-Security-Policy"]="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'self'; frame-ancestors 'none'; form-action 'self'"
            response["Permissions-Policy"]="camera=(), microphone=(), geolocation=()"
        return response
