from django import forms
from .models import TourPackage, Booking, Review


class TourPackageForm(forms.ModelForm):
    """Form for agencies to create/edit tour packages."""

    class Meta:
        model = TourPackage
        fields = [
            'destination', 'title', 'description', 'image', 'price',
            'original_price', 'duration_days', 'duration_nights',
            'group_type', 'pace_level', 'season', 'max_group_size',
            'is_bestseller', 'discount_percent',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-input'
        self.fields['description'].widget = forms.Textarea(
            attrs={'class': 'form-input', 'rows': 5}
        )


class BookingForm(forms.ModelForm):
    """Form for users to book a tour."""

    class Meta:
        model = Booking
        fields = ['booking_date', 'num_travelers', 'notes']
        widgets = {
            'booking_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-input'}),
            'notes': forms.Textarea(attrs={'rows': 3, 'class': 'form-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if 'class' not in field.widget.attrs:
                field.widget.attrs['class'] = 'form-input'


class ReviewForm(forms.ModelForm):
    """Form for users to leave a review."""

    class Meta:
        model = Review
        fields = ['rating', 'comment']
        widgets = {
            'comment': forms.Textarea(attrs={'rows': 4, 'class': 'form-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if 'class' not in field.widget.attrs:
                field.widget.attrs['class'] = 'form-input'
