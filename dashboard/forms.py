from django import forms

from videos.models import Video


class VideoRenameForm(forms.ModelForm):
    class Meta:
        model = Video
        fields = ("title",)
        widgets = {
            "title": forms.TextInput(attrs={"class": "input", "maxlength": 150, "aria-label": "Video title"}),
        }

    def clean_title(self):
        title = (self.cleaned_data.get("title") or "").strip()
        if len(title) < 3:
            raise forms.ValidationError("Please use at least 3 characters for the title.")
        return title


class VideoBulkActionForm(forms.Form):
    ACTION_CHOICES = (
        ("delete", "Delete selected"),
    )
    action = forms.ChoiceField(choices=ACTION_CHOICES)
    video_ids = forms.ModelMultipleChoiceField(
        queryset=Video.objects.none(),
        required=True,
        error_messages={"required": "Select at least one video."},
    )

    def __init__(self, *args, owner=None, **kwargs):
        super().__init__(*args, **kwargs)
        if owner is not None:
            self.fields["video_ids"].queryset = Video.objects.filter(owner=owner)


class VideoFilterForm(forms.Form):
    SORT_CHOICES = (
        ("-created_at", "Newest first"),
        ("created_at", "Oldest first"),
        ("title", "Title A–Z"),
        ("-title", "Title Z–A"),
    )
    STATUS_CHOICES = (("", "All statuses"),) + tuple(Video.Status.choices)

    q = forms.CharField(required=False, label="Search", max_length=150)
    status = forms.ChoiceField(required=False, choices=STATUS_CHOICES)
    sort = forms.ChoiceField(required=False, choices=SORT_CHOICES, initial="-created_at")