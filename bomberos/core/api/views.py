from django.contrib.auth import get_user_model
from rest_framework import viewsets, permissions, mixins
from rest_framework.decorators import action
from rest_framework.response import Response

from core.api.serializers import UserSerializer, UserWriteSerializer

User = get_user_model()

class IsAdminOrSelf(permissions.BasePermission):
    """
    Admin puede todo; un usuario sólo puede ver/editar su propio recurso.
    """
    def has_object_permission(self, request, view, obj):
        return request.user.is_staff or obj == request.user

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all().order_by("id")
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        # para POST/PUT/PATCH usa el serializer de escritura
        if self.action in ["create", "update", "partial_update"]:
            return UserWriteSerializer
        return UserSerializer

    def get_permissions(self):
        # Solo admin puede listar/crear usuarios
        if self.action in ["list", "create"]:
            return [permissions.IsAdminUser()]
        if self.action in ["retrieve", "update", "partial_update", "destroy"]:
            return [IsAdminOrSelf()]
        if self.action in ["me", "set_password"]:
            return [permissions.IsAuthenticated()]
        return super().get_permissions()

    @action(detail=False, methods=["get"])
    def me(self, request):
        """
        /api/v1/users/me/ → perfil del usuario autenticado
        """
        ser = UserSerializer(request.user, context={"request": request})
        return Response(ser.data)

    @action(detail=False, methods=["post"])
    def set_password(self, request):
        """
        /api/v1/users/set_password/  { "password": "..." }
        """
        pwd = request.data.get("password", "")
        if not pwd:
            return Response({"detail": "password requerido"}, status=400)
        u = request.user
        u.set_password(pwd)
        u.save()
        return Response({"detail": "Password actualizado"})
