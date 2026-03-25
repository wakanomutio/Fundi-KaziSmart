from django import forms
from .models import VerificationDocument, PortfolioItem, ProviderSkill, Category


class VerificationDocumentForm(forms.ModelForm):
    class Meta:
        model = VerificationDocument
        fields = ["doc_type", "file"]

from .models import VerificationDocument, PortfolioItem


class VerificationDocumentForm(forms.ModelForm):
    class Meta:
        model = VerificationDocument
        fields = ["doc_type", "file"]


class PortfolioItemForm(forms.ModelForm):
    class Meta:
        model = PortfolioItem
        fields = ["media_type", "media", "caption"]

class ProviderSkillForm(forms.ModelForm):
    class Meta:
        model = ProviderSkill
        fields = ["category", "skill_notes"]