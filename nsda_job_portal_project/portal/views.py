from rest_framework.views import APIView
from rest_framework.authtoken.models import Token
from rest_framework.permissions import IsAuthenticated
from portal.serializers import *
from rest_framework.response import Response
from rest_framework import status

class RegisterAPIView(APIView):

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()

            return Response({
                "success": True,
                "message": "User registered successfully"
            })
            
        return Response({
                "success": False,
                "errors": serializer.errors
            }, status=400)
        

class LoginAPIView(APIView):

    def post(self, request):
        serializer = LoginSerializer(data=request.data)

        if serializer.is_valid():
            data = serializer.validated_data
            username = data['username']
            password = data['password']
            user = authenticate(username=username, password=password)
            
            print("user is: ",user)
            if user:
                token, created = Token.objects.get_or_create(user=user)

                return Response({
                    "success": True,
                    "message": "Login successful",
                    "user_type": user.user_type,
                    "token": token.key 
                }, status=200)
            else:
                return Response({
                    "success": False,
                    "errors": {
                        "credentials": ["Invalid username or password"]
                    }
                }, status=400)
        else:
            return Response({
                    "success": False,
                    "errors": serializer.errors
                }, status=400)
#-----------Profile update
class RecruiterProfileUpdateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request):
        try:
            profile = RecruiterProfile.objects.get(user=request.user)
        except RecruiterProfile.DoesNotExist:
            return Response({
                "success": False,
                "message": "Profile not found"
            }, status=404)

        serializer = RecruiterProfileSerializer(profile, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()
            return Response({
                "success": True,
                "message": "Profile updated successfully",
                "data": serializer.data
            })

        return Response(serializer.errors, status=400)

class JobSeekerProfileUpdateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request):
        try:
            profile = JobSeekerProfile.objects.get(user=request.user)
        except JobSeekerProfile.DoesNotExist:
            return Response({
                "success": False,
                "message": "Profile not found"
            }, status=404)

        serializer = JobSeekerProfileSerializer(profile, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()
            return Response({
                "success": True,
                "message": "Profile updated successfully",
                "data": serializer.data
            })

        return Response(serializer.errors, status=400)
    
#---------------Job model CRUD
class JobListCreateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        if user.user_type == 'recruiter':
            jobs = Job.objects.filter(recruiter=user)

        elif user.user_type == 'jobseeker':
            jobs = Job.objects.all()

        else:
            return Response({
                "success": False,
                "message": "Invalid user type"
            }, status=400)

        serializer = JobSerializer(jobs, many=True)

        return Response({
            "success": True,
            "count": len(serializer.data),
            "data": serializer.data
        })


    def post(self, request):

        if request.user.user_type != 'recruiter':
            return Response({
                "success": False,
                "message": "Only recruiters can post jobs"
            }, status=403)

        serializer = JobSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save(recruiter=request.user)

            return Response({
                "success": True,
                "message": "Job Created successfully",
                "data": serializer.data
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=400)
    
class JobDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, id):
        try:
            return Job.objects.get(id=id)
        except Job.DoesNotExist:
            return None

    def get(self, request, id):
        job = self.get_object(id)

        if not job:
            return Response({
                "success": False,
                "message": "Job not found"
            }, status=404)

        serializer = JobSerializer(job)

        return Response({
            "success": True,
            "data": serializer.data
        })

    def put(self, request, id):
        job = self.get_object(id)

        if not job:
            return Response({
                "success": False,
                "message": "Job not found"
            }, status=404)

        if job.recruiter != request.user:
            return Response({
                "success": False,
                "message": "Not allowed"
            }, status=403)

        serializer = JobSerializer(job, data=request.data)

        if serializer.is_valid():
            serializer.save()

            return Response({
                "success": True,
                "message": "Job Updated successfully",
                "data": serializer.data
            })

        return Response(serializer.errors, status=400)

    def delete(self, request, id):
        job = self.get_object(id)

        if not job:
            return Response({
                "success": False,
                "message": "Job not found"
            }, status=404)

        if job.recruiter != request.user:
            return Response({
                "success": False,
                "message": "Not allowed"
            }, status=403)

        job.delete()

        return Response({
            "success": True,
            "message": "Job deleted successfully"
        }, status=204)
        

#-----------Apply job
class ApplyJobAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if request.user.user_type != 'jobseeker':
            return Response({
                "success": False,
                "message": "Only job seekers can apply"
            }, status=403)

        job_id = request.data.get('job_id')
        if not job_id:
            return Response({
                "success": False,
                "message": "job_id is required in request body"
            }, status=400)

        try:
            job = Job.objects.get(id=job_id)
        except Job.DoesNotExist:
            return Response({
                "success": False,
                "message": "Job not found"
            }, status=404)

        if JobApplication.objects.filter(job=job, applicant=request.user).exists():
            return Response({
                "success": False,
                "message": "Already applied"
            }, status=400)

        JobApplication.objects.create(
            job=job,
            applicant=request.user
        )

        return Response({
            "success": True,
            "message": "Applied successfully"
        })

#---Recruiter can view applicants(Job Wise)
class JobApplicantsAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, job_id):

        if request.user.user_type != 'recruiter':
            return Response({
                "success": False,
                "message": "Only recruiters allowed"
            }, status=403)

        try:
            job = Job.objects.get(id=job_id)
        except Job.DoesNotExist:
            return Response({"message": "Job not found"}, status=404)

        if job.recruiter != request.user:
            return Response({
                "success": False,
                "message": "Not allowed"
            }, status=403)

        applications = JobApplication.objects.filter(job=job)

        data = []
        for app in applications:
            data.append({
                "applicant_id": app.applicant.id,
                "username": app.applicant.username,
                "email": app.applicant.email,
                "applied_at": app.applied_at
            })

        return Response({
            "success": True,
            "job": job.title,
            "total_applicants": applications.count(),
            "applicants": data
        })

#------Job Seeker can view own applied jobs
class MyAppliedJobsAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):

        if request.user.user_type != 'jobseeker':
            return Response({
                "success": False,
                "message": "Only job seekers allowed"
            }, status=403)

        applications = JobApplication.objects.filter(applicant=request.user)

        serializer = JobApplicationSerializer(applications, many=True)

        return Response({
            "success": True,
            "message": "Data retreived successfully.",
            "count": applications.count(),
            "data": serializer.data
        })