from django.http import JsonResponse
from django.contrib.auth import get_user_model, authenticate, login
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import logout
import json

User = get_user_model()


@csrf_exempt
def signup(request):
    """
    Sign up endpoint for both doctors and patients.
    Passwords are stored hashed via Django's create_user.
    """
    if request.method != "POST":
        return JsonResponse({"error": "Only POST allowed"}, status=405)

    data = json.loads(request.body or "{}")

    username = data.get("username")
    email = data.get("email")
    password = data.get("password")
    confirm_password = data.get("confirm_password")
    role = data.get("role")

    if role not in ("doctor", "patient"):
        return JsonResponse({"error": "Role must be 'doctor' or 'patient'"}, status=400)

    # check password match
    if password != confirm_password:
        return JsonResponse({"error": "Passwords do not match"}, status=400)

    # check username exists
    if User.objects.filter(username=username).exists():
        return JsonResponse({"error": "Username already exists"}, status=400)

    # check email exists
    if User.objects.filter(email=email).exists():
        return JsonResponse({"error": "Email already registered"}, status=400)

    user = User.objects.create_user(
        username=username,
        email=email,
        password=password,
        role=role,
    )

    return JsonResponse(
        {
            "message": "User created successfully",
            "username": user.username,
            "role": user.role,
        }
    )


@csrf_exempt
def login_user(request):
    """
    Session-based login for both roles.
    """
    if request.method != "POST":
        return JsonResponse({"error": "Only POST allowed"}, status=405)

    data = json.loads(request.body or "{}")

    user = authenticate(
        username=data.get("username"),
        password=data.get("password"),
    )

    if user:
        login(request, user)
        return JsonResponse({"message": "Login successful", "role": user.role})

    return JsonResponse({"error": "Invalid credentials"}, status=400)


@csrf_exempt
def logout_user(request):

    if request.method != "POST":
        return JsonResponse({"error": "Only POST allowed"}, status=405)

    logout(request)

    return JsonResponse({"message": "Logged out successfully"})
