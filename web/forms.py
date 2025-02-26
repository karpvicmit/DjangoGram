from django import forms
from django.contrib.auth.forms import UserCreationForm
from core.models import User, Profile, Post, PostImage, PostTag, Comment, Message, Chat
from django.forms import inlineformset_factory

class UserForm(UserCreationForm):
    email = forms.EmailField(required=True, help_text="Required. Enter a valid email address.")
    first_name = forms.CharField(required=True, max_length=100)
    last_name = forms.CharField(required=True, max_length=100)
    bio = forms.CharField(widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'About you'}),
                          required=False)
    avatar = forms.ImageField(widget=forms.FileInput(attrs={'class': 'form-control'}),
                              required=False)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2", "first_name", "last_name", "bio", "avatar")

        def save(self, commit=True):
            user = super().save(commit=False)
            user.email = self.cleaned_data["email"]
            user.is_active = True
            user.set_password(self.cleaned_data["password1"])  # Хешируем пароль

            if commit:
                user.save()

                # Checking the existence of a profile
                profile, created = Profile.objects.get_or_create(
                    user=user,
                    defaults={
                        'full_name': f'{self.cleaned_data["first_name"]} {self.cleaned_data["last_name"]}',
                        'bio': self.cleaned_data["bio"],
                        'avatar': self.cleaned_data["avatar"]
                    }
                )
            return user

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

class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class ChatForm(forms.ModelForm):
    members = forms.ModelMultipleChoiceField(
        queryset=User.objects.all(),
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-control'}),
        required=True,
        label="Members"
    )

    class Meta:
        model = Chat
        fields = ['name', 'avatar', 'type', 'members']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'avatar': forms.FileInput(attrs={'class': 'form-control'}),
            'type': forms.Select(attrs={'class': 'form-control'}),
        }

    def save(self, commit=True):
        chat = super().save(commit=False)
        chat.avatar = self.cleaned_data['avatar']
        chat.type = self.cleaned_data['type']
        if commit:
            chat.save()
            chat.name = f"Chat #{chat.id}" if self.cleaned_data['name'] == "" else self.cleaned_data['name']
            chat.members.set(self.cleaned_data['members'])
        return chat
