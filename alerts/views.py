from django.shortcuts import render, get_object_or_404, redirect

# Create your views here.
from .models import PersonneDisparue, Commentaire, Temoignage, Indice
from .forms import DisparitionForm, CommentaireForm
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.urls import reverse_lazy
from django.views import generic
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse

import requests

def home(request):
    query = request.GET.get('q') # Pour la recherche par nom
    region_filter = request.GET.get('region') # Pour le filtre par région
    
    # On commence par tous les posts payés
    disparitions = PersonneDisparue.objects.filter(est_paye=True)

    # Si l'utilisateur a tapé un nom
    if query:
        disparitions = disparitions.filter(nom_complet__icontains=query)
    
    # Si l'utilisateur a choisi une région
    if region_filter:
        disparitions = disparitions.filter(region=region_filter)

    disparitions = disparitions.order_by('-date_creation')
    
    # On passe aussi la liste des régions pour remplir le menu déroulant
    regions = PersonneDisparue.REGION_CHOICES
    
    temoignages = Temoignage.objects.all().order_by('-date_publication')[:3] # Les 3 derniers

    return render(request, 'alerts/home.html', {
        'disparitions': disparitions,
        'regions': regions,
        'temoignages': temoignages
    })
    
    

def detail_disparition(request, pk):
    disparition = get_object_or_404(PersonneDisparue, pk=pk)
    return render(request, 'alerts/detail.html', {'disparition': disparition})

def creer_signalement(request):
    if request.method == 'POST':
        form = DisparitionForm(request.POST, request.FILES)
        if form.is_valid():
            nouveau_post = form.save(commit=False)
            if request.user.is_authenticated:
                nouveau_post.auteur = request.user
            else:
                # Pour le test, on peut assigner à l'admin si non connecté
                from django.contrib.auth.models import User
                nouveau_post.auteur = User.objects.first() 
            
            nouveau_post.save()
            # On redirigera vers le paiement plus tard, pour l'instant retour accueil
            return redirect('page_paiement', pk=nouveau_post.pk)
    else:
        form = DisparitionForm()
    
    return render(request, 'alerts/creer_signalement.html', {'form': form})

def page_paiement(request, pk):
    disparition = get_object_or_404(PersonneDisparue, pk=pk)
    return render(request, 'alerts/paiement.html', {'disparition': disparition})

class SignUpView(generic.CreateView):
    form_class = UserCreationForm
    success_url = reverse_lazy('login')
    template_name = 'registration/signup.html'
    
def envoyer_indice(request, pk):
    if request.method == 'POST':
        disparition = get_object_or_404(PersonneDisparue, pk=pk)
        nom = request.POST.get('nom')
        tel = request.POST.get('telephone')
        msg = request.POST.get('message')
        
        if tel and msg:
            Indice.objects.create(
                disparition=disparition,
                nom_informateur=nom or "Anonyme",
                telephone=tel,
                message=msg
            )
            messages.success(request, "Merci ! Votre information a été transmise à la famille et aux autorités.")
        else:
            messages.error(request, "Veuillez remplir le téléphone et le message.")
            
    return redirect('detail_disparition', pk=pk)

def initier_paiement(request, pk):
    disparition = get_object_or_404(PersonneDisparue, pk=pk)
    
    # Configuration (À remplacer par tes vraies clés plus tard)
    service_key = "TA_CLE_MONETBIL" 
    montant = 500 # Prix du service en FCFA
    
    data = {
        'service': service_key,
        'amount': montant,
        'phonenumber': disparition.telephone_contact, # Optionnel
        'currency': 'XAF',
        'order_id': disparition.id,
        'description': f"Signalement de {disparition.nom_complet}",
        'return_url': request.build_absolute_uri(reverse('home')),
        'notify_url': request.build_absolute_uri(reverse('payment_webhook')), # Important !
    }
    
    # On envoie la requête à Monetbil
    response = requests.post('https://api.monetbil.com/payment/v1/placePayment', data=data)
    result = response.json()
    
    if result.get('status') == 'success':
        return redirect(result.get('payment_url')) # Redirige vers la page Orange/MTN
    else:
        messages.error(request, "Erreur lors de l'initialisation du paiement.")
        return redirect('page_paiement', pk=pk)
    
from .forms import CommentaireForm

def detail_disparition(request, pk):
    disparition = get_object_or_404(PersonneDisparue, pk=pk)
    commentaires = disparition.commentaires.all().order_by('-date_creation')
    
    if request.method == 'POST':
        form = CommentaireForm(request.POST)
        if form.is_valid():
            nouveau_commentaire = form.save(commit=False)
            nouveau_commentaire.disparition = disparition
            # Si l'utilisateur est connecté, on l'associe, sinon anonyme
            if request.user.is_authenticated:
                nouveau_commentaire.auteur = request.user
            nouveau_commentaire.save()
            messages.success(request, "Commentaire publié !")
            return redirect('detail_disparition', pk=pk)
    else:
        form = CommentaireForm()

    return render(request, 'alerts/detail.html', {
        'disparition': disparition,
        'commentaires': commentaires,
        'form': form
    })
    

    
@login_required
def mes_signalements(request):
    mes_posts = PersonneDisparue.objects.filter(auteur=request.user).order_by('-date_creation')
    return render(request, 'alerts/mes_signalements.html', {'mes_posts': mes_posts})

@login_required
def marquer_retrouve(request, pk):
    post = get_object_or_404(PersonneDisparue, pk=pk, auteur=request.user)
    post.statut = 'RETROUVE'
    post.save()
    messages.success(request, f"Excellente nouvelle ! {post.nom_complet} a été marqué comme retrouvé.")
    return redirect('mes_signalements')

@login_required
def like_disparition(request, pk):
    post = get_object_or_404(PersonneDisparue, pk=pk)
    if post.likes.filter(id=request.user.id).exists():
        post.likes.remove(request.user)
    else:
        post.likes.add(request.user)
    return redirect('detail_disparition', pk=pk)

@csrf_exempt
def payment_webhook(request):
    if request.method == 'POST':
        order_id = request.POST.get('order_id')
        status = request.POST.get('status')
        
        if status == 'success':
            post = PersonneDisparue.objects.get(id=order_id)
            post.est_paye = True
            post.payment_status = 'PAID'
            post.save()
            return HttpResponse(status=200)
    return HttpResponse(status=400)