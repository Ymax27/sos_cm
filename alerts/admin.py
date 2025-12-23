from django.contrib import admin

# Register your models here.
from .models import PersonneDisparue, Temoignage, Commentaire, Indice

admin.site.register(Temoignage)
admin.site.register(Indice)

@admin.register(PersonneDisparue)
class PersonneDisparueAdmin(admin.ModelAdmin):
    list_display = ('nom_complet', 'region', 'statut', 'est_paye', 'date_creation')
    list_filter = ('statut', 'region', 'est_paye')
    search_fields = ('nom_complet', 'lieu_disparition')