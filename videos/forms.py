from django import forms

from core.models import AIToolSetting

from .models import Video


class VideoCreateForm(forms.Form):
    tool = forms.ChoiceField(label="AI tool", choices=[(Video.Tool.TEXT_TO_VIDEO, "Text to Video"), (Video.Tool.IMAGE_TO_VIDEO, "Image to Video"), (Video.Tool.SCRIPT_TO_VIDEO, "Script to Video"), (Video.Tool.VOICEOVER, "AI Voiceover"), (Video.Tool.CAPTIONS, "Auto Captions")])
    title = forms.CharField(max_length=150)
    prompt = forms.CharField(widget=forms.Textarea(attrs={"rows": 4, "placeholder": "Describe your video…"}), min_length=10)
    aspect_ratio = forms.ChoiceField(choices=[("16:9", "16:9 Landscape"), ("9:16", "9:16 Portrait"), ("1:1", "1:1 Square")], initial="16:9")
    duration_seconds = forms.IntegerField(min_value=5, max_value=120, initial=15)
    resolution = forms.ChoiceField(choices=[("720p", "720p"), ("1080p", "1080p"), ("4K", "4K")], initial="720p")
    style = forms.ChoiceField(choices=[("cinematic", "Cinematic"), ("animated", "Animated"), ("corporate", "Corporate"), ("minimal", "Minimal")], initial="cinematic")
    voice = forms.CharField(max_length=40, required=False)
    music = forms.CharField(max_length=40, required=False)

    def clean_tool(self):
        key = self.cleaned_data["tool"]
        if not AIToolSetting.objects.filter(key=key, enabled=True).exists() and AIToolSetting.objects.filter(key=key).exists():
            raise forms.ValidationError("This AI tool is currently disabled.")
        return key