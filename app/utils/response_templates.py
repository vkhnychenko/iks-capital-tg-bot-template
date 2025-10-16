from starlette.responses import Response


def show_password_response(password: str, identity: str) -> Response:
    return Response(
        content=f"""
                    <script>
                        alert("Password: {password}");
                        window.location.href = '/admin/{identity}/list';
                    </script>
                    """,
        media_type="text/html",
    )
