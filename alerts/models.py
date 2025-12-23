from django.db import models
from django.contrib.auth.models import User

class PersonneDisparue(models.Model):
    STATUS_CHOICES = [
        ('DISPARU', 'Toujours recherché'),
        ('RETROUVE', 'Retrouvé'),
    ]

    REGION_CHOICES = [
        ('AD', 'Adamaoua'), ('CE', 'Centre'), ('ES', 'Est'), ('EN', 'Extrême-Nord'),
        ('LT', 'Littoral'), ('NO', 'Nord'), ('NW', 'Nord-Ouest'), ('OU', 'Ouest'),
        ('SU', 'Sud'), ('SW', 'Sud-Ouest'),
    ]
    
    likes = models.ManyToManyField(User, related_name='likes_disparition', blank=True)
    @property
    def total_likes(self):
        return self.likes.count()
    auteur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='publications')
    nom_complet = models.CharField(max_length=100)
    age_approximatif = models.IntegerField()
    description_physique = models.TextField(help_text="Taille, vêtements, signes distinctifs...")
    lieu_disparition = models.CharField(max_length=200, help_text="Ville, quartier ou village")
    region = models.CharField(max_length=2, choices=REGION_CHOICES)
    date_disparition = models.DateTimeField()
    photo = models.ImageField(upload_to='disparitions/')
    telephone_contact = models.CharField(max_length=20, verbose_name="Téléphone de la famille")
    transaction_id = models.CharField(max_length=100, blank=True, null=True)
    payment_status = models.CharField(max_length=20, default='PENDING')
    
    vues = models.PositiveIntegerField(default=0)
    partages = models.PositiveIntegerField(default=0)
    partages = models.PositiveIntegerField(default=0)
    
    # Pour la carte (facultatif au début, mais on prévoit les champs)
    latitude = models.FloatField(blank=True, null=True)
    longitude = models.FloatField(blank=True, null=True)

    statut = models.CharField(max_length=10, choices=STATUS_CHOICES, default='DISPARU')
    est_paye = models.BooleanField(default=False)
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nom_complet} ({self.statut})"
    
# Ajoutez "Commentaire" à la fin de alerts/models.py

class Commentaire(models.Model):
    disparition = models.ForeignKey(PersonneDisparue, on_delete=models.CASCADE, related_name='commentaires')
    auteur = models.ForeignKey(User, on_delete=models.CASCADE)
    contenu = models.TextField(max_length=200)
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Commentaire de {self.auteur.username} sur {self.disparition.nom_complet}"

class Temoignage(models.Model):
    nom_famille = models.CharField(max_length=100)
    message = models.TextField()
    photo_retrouvee = models.ImageField(upload_to='temoignages/', blank=True, null=True)
    date_publication = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Témoignage de la famille {self.nom_famille}"
    
class Indice(models.Model):
    disparition = models.ForeignKey(PersonneDisparue, on_delete=models.CASCADE, related_name='indices')
    nom_informateur = models.CharField(max_length=100, blank=True, default="Anonyme")
    telephone = models.CharField(max_length=20)
    message = models.TextField()
    date_envoi = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Indice sur {self.disparition.nom_complet}"