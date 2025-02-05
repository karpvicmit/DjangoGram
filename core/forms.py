from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Profile, Post, PostImage, PostTag, Comment
from django.forms import inlineformset_factory

class UserForm(UserCreationForm):
    email = forms.EmailField(required=True, help_text="Required. Enter a valid email address.")
    full_name = forms.CharField(required=True, max_length=100)
    bio = forms.CharField(widget=forms.Textarea, required=False)
    avatar = forms.ImageField(required=False)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2", "full_name", "bio", "avatar")

    # def save(self, commit=True):
    #     user = super().save(commit=False)
    #     user.email = self.cleaned_data["email"]
    #     if commit:
    #         user.save()
    #         Profile.objects.create(
    #             user=user,
    #             full_name=self.cleaned_data["full_name"],
    #             bio=self.cleaned_data["bio"],
    #             avatar=self.cleaned_data["avatar"]
    #         )
    #     return user

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['avatar', 'bio', 'full_name']
        widgets = {
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'About you'}),
            'full_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Your full name'}),
        }

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class PostImageForm(forms.ModelForm):
    class Meta:
        model = PostImage
        fields = ['image_url']
        widgets = {
            'id': forms.HiddenInput(),
        }

PostImageFormSet = inlineformset_factory(Post, PostImage, PostImageForm, extra=1, can_delete=True)


class PostTagForm(forms.ModelForm):
    class Meta:
        model = PostTag
        fields = ['name']
        widgets = {
            'id': forms.HiddenInput(),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
        }

PostTagFormSet = inlineformset_factory(Post, PostTag, PostTagForm, extra=1, can_delete=True)

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

