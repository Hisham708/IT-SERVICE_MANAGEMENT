from django.db import models
from django.utils import timezone
import datetime

class EmailOTP(models.Model):
    """
    Stores OTP codes for email verification during user registration.
    """
    email = models.EmailField(db_index=True)
    otp = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_verified = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Email OTP'
        verbose_name_plural = 'Email OTPs'

    def __str__(self):
        return f"OTP for {self.email} ({'Verified' if self.is_verified else 'Pending'})"

    def is_valid(self):
        return (not self.is_verified) and (timezone.now() <= self.expires_at)
