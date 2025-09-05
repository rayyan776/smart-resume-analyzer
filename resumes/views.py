from django.shortcuts import render, get_object_or_404, redirect
from .forms import ResumeUploadForm
from .models import Resume
from .utils import parse_resume
from django.db.models import Q
from django.contrib import messages
from django.core.paginator import Paginator
import datetime


def upload_resume(request):
    if request.method == "POST":
        form = ResumeUploadForm(request.POST, request.FILES)
        if form.is_valid():
            file = form.cleaned_data['file']
            data = parse_resume(file)
            Resume.objects.create(**data)
            return redirect("resume_list")
    else:
        form = ResumeUploadForm()
    return render(request, "resumes/upload.html", {"form": form})


def home(request):
    stats = {
        "total_resumes": Resume.objects.count(),
    }
    return render(request, "resumes/home.html", {"stats": stats})


def resume_list(request):
    query = request.GET.get("q", "")
    resumes = Resume.objects.all()

    if query:
        resumes = resumes.filter(
            Q(name__icontains=query) |
            Q(email__icontains=query) |
            Q(skills__icontains=query) |
            Q(experience__icontains=query) |
            Q(education__icontains=query)
        )

    # ✅ Pagination (10 resumes per page)
    paginator = Paginator(resumes.order_by("-uploaded_at"), 10)
    page_number = request.GET.get("page")
    resumes_page = paginator.get_page(page_number)

    return render(request, "resumes/list.html", {
        "resumes": resumes_page,
        "query": query,
    })


def resume_detail(request, pk):
    resume = get_object_or_404(Resume, pk=pk)
    return render(request, "resumes/detail.html", {"resume": resume})


def delete_resume(request, pk):
    resume = get_object_or_404(Resume, pk=pk)
    resume.delete()
    messages.success(request, f"Resume '{resume.name}' deleted successfully.")
    return redirect("resume_list")


# ✅ New Dashboard View
def dashboard(request):
    # --- Quick Stats ---
    total_resumes = Resume.objects.count()
    unique_skills = 0
    education_count = Resume.objects.exclude(education="").count()
    last_upload = Resume.objects.order_by("-uploaded_at").first()

    # Collect all unique skills
    all_skills = []
    for r in Resume.objects.exclude(skills=""):
        all_skills.extend([s.strip().lower() for s in r.skills.split(",") if s.strip()]) # type: ignore
    unique_skills = len(set(all_skills))

    stats = {
        "total_resumes": total_resumes,
        "unique_skills": unique_skills,
        "education_count": education_count,
        "last_upload": last_upload.uploaded_at if last_upload else None,
    }

    # --- HR Requirements Search ---
    results = []
    req_skills = request.GET.get("skills", "")
    req_edu = request.GET.get("education", "")

    if req_skills or req_edu:
        req_skill_list = [s.strip().lower() for s in req_skills.split(",") if s.strip()]
        req_edu = req_edu.lower()

        for resume in Resume.objects.all():
            score = 0
            total = 0

            # Skill matching
            if req_skill_list:
                resume_skills = [s.strip().lower() for s in resume.skills.split(",") if s.strip()] # type: ignore
                matched = len(set(req_skill_list) & set(resume_skills))
                total += len(req_skill_list)
                score += matched

            # Education keyword matching
            if req_edu:
                total += 1
                if resume.education and req_edu in resume.education.lower():
                    score += 1

            if total > 0:
                percentage = round((score / total) * 100, 2)
                results.append({"resume": resume, "score": percentage})

        # Sort results by compatibility
        results.sort(key=lambda x: x["score"], reverse=True)

    return render(request, "resumes/dashboard.html", {"stats": stats, "results": results})
