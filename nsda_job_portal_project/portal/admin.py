from django.contrib import admin
from portal.models import *

admin.site.register([AuthUserModel, JobSeekerProfile, RecruiterProfile, Job, JobApplication])