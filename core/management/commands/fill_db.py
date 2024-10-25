from django.core.management.base import BaseCommand
from faker import Faker
from core.models import Profile, Post, Comment, PostLike, CommentLike, PostImage
from django.contrib.auth.models import User
import random

class Command(BaseCommand):
    help = 'Populate the database with fake data'

    def handle(self, *args, **kwargs):
        fake = Faker()

        # Побудова користувачів
        for _ in range(10):
            user = User.objects.create_user(
                username=fake.user_name(),
                email=fake.email(),
                password='password123'
            )
            # Побудова профілів користувачів
            Profile.objects.create(
                user=user,
                full_name=fake.name(),
                bio=fake.text(max_nb_chars=100),
                avatar=fake.image_url()
            )

        users = User.objects.all()

        # Побудова постів
        for _ in range(30):
            post = Post.objects.create(
                user=random.choice(users),
                content=fake.text(max_nb_chars=200)
            )

            # Побудова зображень до постів
            PostImage.objects.create(
                post=post,
                image_url=fake.image_url()
            )

            # Побудова коментарів до постів
            for _ in range(random.randint(0, 10)):
                Comment.objects.create(
                    post=post,
                    user=random.choice(users),
                    content=fake.text(max_nb_chars=100)
                )

            # Лайки до постів
            for _ in range(random.randint(0, 5)):
                PostLike.objects.create(
                    user=random.choice(users),
                    post=post,
                    value=random.choice([True, False])
                )

        # Лайки до комментарів
        comments = Comment.objects.all()
        for comment in comments:
            for _ in range(random.randint(0, 3)):
                CommentLike.objects.create(
                    user=random.choice(users),
                    comment=comment,
                    value=random.choice([True, False])
                )

        self.stdout.write(self.style.SUCCESS('Successfully populated the database with fake data'))
