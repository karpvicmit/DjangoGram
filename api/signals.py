from django.dispatch import receiver
from django.db.models.signals import post_save
from core.models import User, Profile

BLOCK_SIGNAL = False
@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance, full_name=instance.get_full_name(), bio='')
