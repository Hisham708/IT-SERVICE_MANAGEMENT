import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'it_services.settings')
django.setup()

from django.contrib.auth.models import User

def create_admin():
    username = os.getenv('DJANGO_SUPERUSER_USERNAME', 'admin')
    email = os.getenv('DJANGO_SUPERUSER_EMAIL', 'admin@360ithub.com')
    password = os.getenv('DJANGO_SUPERUSER_PASSWORD', 'adminpassword123')

    user, created = User.objects.get_or_create(username=username, defaults={'email': email})
    user.is_staff = True
    user.is_superuser = True
    user.first_name = "Super"
    user.last_name = "Admin"
    user.set_password(password)
    user.save()

    if created:
        print(f"Superuser '{username}' successfully created with password '{password}'.")
    else:
        print(f"Superuser '{username}' already existed; password has been updated to '{password}'.")

if __name__ == '__main__':
    create_admin()
