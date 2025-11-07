from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from rest_framework import serializers

User = get_user_model()

class GroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = Group
        fields = ["id", "name"]

class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField(read_only=True)
    image = serializers.SerializerMethodField(read_only=True)
    groups = GroupSerializer(many=True, read_only=True)

    class Meta:
        model = User
        # expón lo que necesites; evita password en lectura
        fields = [
            "id", "username", "first_name", "last_name", "email",
            "full_name", "image", "date_joined", "last_login",
            "is_active", "is_staff", "groups",
        ]
        read_only_fields = ["date_joined", "last_login", "is_staff"]

    def get_full_name(self, obj):
        return obj.get_full_name()

    def get_image(self, obj):
        # usa tu método del modelo si existe
        try:
            return obj.get_image()
        except Exception:
            # fallback absoluto si hay media real
            request = self.context.get("request")
            if getattr(obj, "image", None) and getattr(obj.image, "url", None) and request:
                return request.build_absolute_uri(obj.image.url)
            return None


class UserWriteSerializer(serializers.ModelSerializer):
    # Serializer para crear/editar (permite password y groups por id)
    password = serializers.CharField(write_only=True, required=False, allow_blank=True)
    group_ids = serializers.ListField(
        child=serializers.IntegerField(), write_only=True, required=False
    )

    class Meta:
        model = User
        fields = [
            "id", "username", "first_name", "last_name", "email",
            "password", "image", "is_active", "group_ids",
        ]

    def create(self, validated_data):
        group_ids = validated_data.pop("group_ids", [])
        password = validated_data.pop("password", "")
        user = User(**validated_data)
        if password:
            user.set_password(password)
        else:
            # por seguridad, genera un password aleatorio si no viene
            user.set_unusable_password()
        user.save()
        if group_ids:
            user.groups.set(Group.objects.filter(id__in=group_ids))
        return user

    def update(self, instance, validated_data):
        group_ids = validated_data.pop("group_ids", None)
        password = validated_data.pop("password", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password is not None and password != "":
            instance.set_password(password)
        instance.save()
        if group_ids is not None:
            instance.groups.set(Group.objects.filter(id__in=group_ids))
        return instance
