from django.contrib.auth.models import AbstractUser
from django.db import models

class AuthUserModel(AbstractUser):
    USER_TYPE_CHOICES = (
        ('recruiter', 'Recruiter'),
        ('jobseeker', 'JobSeeker'),
    )
    display_name = models.CharField(max_length=150, null=True)
    user_type = models.CharField(max_length=20, choices=USER_TYPE_CHOICES, null=True)
    def __str__(self):
        return f'{self.display_name}-{self.username}-{self.user_type}'
    

class RecruiterProfile(models.Model):
    user = models.OneToOneField(AuthUserModel, on_delete=models.CASCADE, null=True)
    company_name = models.CharField(max_length=255, null=True)
    company_info = models.TextField(null=True)
    
    def __str__(self):
        return f'{self.user.username}-{self.company_name}'

class JobSeekerProfile(models.Model):
    user = models.OneToOneField(AuthUserModel, on_delete=models.CASCADE, null=True)
    skills = models.TextField(null=True)
    resume = models.FileField(upload_to='resumes/', null=True)
    
    def __str__(self):
        return f'{self.user.username}'
    

class Job(models.Model):
    recruiter = models.ForeignKey(AuthUserModel, on_delete=models.CASCADE, null=True)
    title = models.CharField(max_length=255, null=True)
    openings = models.IntegerField(null=True)
    category = models.CharField(max_length=100, null=True)
    description = models.TextField(null=True)
    skills_required = models.TextField(null=True)
    created_at = models.DateTimeField(auto_now_add=True, null=True)
    
    def __str__(self):
        return f'{self.title}'
    
class JobApplication(models.Model):
    job = models.ForeignKey(Job, on_delete=models.CASCADE, null=True)
    applicant = models.ForeignKey(AuthUserModel, on_delete=models.CASCADE, null=True)
    applied_at = models.DateTimeField(auto_now_add=True, null=True)
    
    def __str__(self):
        return f'{self.applicant.username}-{self.job.title}'