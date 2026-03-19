from django.urls import path
from portal.views import *

urlpatterns = [
    path('register/',RegisterAPIView.as_view()),
    path('login/',LoginAPIView.as_view()),
    
    path('recruiter-profile-update/', RecruiterProfileUpdateAPIView.as_view()),
    path('jobseeker-profile-update/', JobSeekerProfileUpdateAPIView.as_view()),
    
    path('jobs/', JobListCreateAPIView.as_view()),
    path('job-detail/<int:id>/', JobDetailAPIView.as_view()),
    
    path('apply/', ApplyJobAPIView.as_view()),
    path('my-applied-jobs/', MyAppliedJobsAPIView.as_view()),
    path('job/<int:job_id>/applicants/', JobApplicantsAPIView.as_view()),
]