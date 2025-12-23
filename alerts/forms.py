from django import forms
from .models import PersonneDisparue, Commentaire

class DisparitionForm(forms.ModelForm):
    class Meta:
        model = PersonneDisparue
        # On ne demande pas 'auteur', 'est_paye', 'latitude', 'longitude' à l'utilisateur ici
        fields = ['nom_complet', 'age_approximatif','telephone_contact', 'description_physique', 
                  'lieu_disparition', 'region', 'date_disparition', 'photo']
        
        widgets = {
            'date_disparition': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-input'}),
            'description_physique': forms.Textarea(attrs={'rows': 3}),
        }
        
class CommentaireForm(forms.ModelForm):
    class Meta:
        model = Commentaire
        fields = ['contenu']
        widgets = {
            'contenu': forms.Textarea(attrs={ # Remplace widgets.Textarea par forms.Textarea
                'class': 'w-full px-4 py-3 rounded-2xl bg-slate-50 border-none ring-1 ring-slate-200 focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Écrivez un message de soutien ou une information...',
                'rows': 2
            }),
        }