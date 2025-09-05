from django.db import models

class Resume(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True, null=True)
    skills = models.TextField(blank=True, null=True)
    experience = models.TextField(blank=True, null=True)
    education = models.TextField(blank=True, null=True)
    projects = models.JSONField(blank=True, null=True)  # NEW FIELD
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Normalize skills before saving
        if self.skills:
            cleaned = self.skills.replace("\n", ",").replace(";", ",")
            skills_list = [s.strip() for s in cleaned.split(",") if s.strip()]
            unique_skills = []
            for skill in skills_list:
                if skill.lower() not in [s.lower() for s in unique_skills]:
                    unique_skills.append(skill)
            self.skills = ", ".join(unique_skills)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name
