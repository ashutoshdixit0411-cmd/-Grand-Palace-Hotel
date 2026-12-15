
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class RegisterForm(UserCreationForm):

    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    email = forms.EmailField(required=True)

    phone = forms.RegexField(
        regex=r'^[6-9]\d{9}$',
        error_messages={
            'invalid': 'Enter a valid 10 digit mobile number.'
        }
    )

    address = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3})
    )

    class Meta:
        model = User
        fields = [
            'email',
            'first_name',
            'last_name',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields.pop('username', None)

        self.order_fields([
            'first_name',
            'last_name',
            'email',
            'phone',
            'address',
            'password1',
            'password2',
        ])

        for field in self.fields.values():
            field.widget.attrs.update({
                'class': 'auth-input'
            })

    # EMAIL VALIDATION

    def clean_email(self):

        email = self.cleaned_data['email'].lower()

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "This email is already registered."
            )

        allowed_domains = [
            'gmail.com',
            'yahoo.com',
            'outlook.com',
            'hotmail.com'
        ]

        domain = email.split('@')[-1]

        if domain not in allowed_domains:
            raise forms.ValidationError(
                "Please enter a valid email domain."
            )

        return email

    # SAVE USER

    def save(self, commit=True):

        user = super().save(commit=False)

        email = self.cleaned_data['email'].lower()

        # CREATE A UNIQUE USERNAME

        username = email
        count = 1

        while User.objects.filter(username=username).exists():

            username = email + str(count)
            count += 1

        user.username = username
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.email = email

        if commit:
            user.save()
            self.save_m2m()

        return user
