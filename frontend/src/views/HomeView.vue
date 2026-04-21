<template>
  <div class="home">

    <!-- NAVBAR -->
    <nav class="navbar">
      <div class="nav-container">

        <!-- Logo -->
        <div class="nav-logo">
          <span class="logo-civic">Civic</span><span class="logo-tech">Tech CI</span>
        </div>
        <!-- Menu -->
        <ul class="nav-menu">
          <li><a href="#" class="nav-link active">Accueil</a></li>
          <li><a href="#lois" class="nav-link">Lois</a></li>
          <li><a href="#petitions" class="nav-link">Pétitions</a></li>
          <li><a href="#legislation" class="nav-link">Actualités législatives</a></li>
          <li><a href="#civicbot" class="nav-link">CivicBot IA</a></li>
          <li><a href="#localite" class="nav-link">J'aime ma localité </a></li>
        </ul>

        <!-- Navbar Search removed as per user request -->


      <!-- Auth buttons -->
<div class="nav-auth" v-if="!isConnected">
  <router-link to="/" class="btn-connexion">Connexion</router-link>
  <router-link to="/" class="btn-inscription">
    <img src="../assets/CitoyenInscrit.png" class="btn-icon" />
    S'inscrire
  </router-link>
</div>
<div class="nav-auth" v-else>
  <!--  Le nom cliquable qui redirige vers /compte -->
  <router-link to="/compte" class="nav-username">
    <img src="../assets/nom_utilisateur.png" class="btn-icon" />
    {{ username }}
  </router-link>
  <button @click="seDeconnecter" class="btn-connexion">Déconnexion</button>
</div>
      </div>
    </nav>

    <!--  HERO -->
    <section class="hero">
      <div class="hero-content">
        <div class="hero-badge">Plateforme numérique pour la transparence et la participation citoyenne en Côte d’Ivoire</div>
        <h1 class="hero-title">
          La voix du citoyen<br/>
          <span class="hero-title-accent">ivoirien</span>
        </h1>
        <p class="hero-subtitle">
          Accédez aux projets de loi, participez aux débats citoyens,<br/>
          et faites entendre votre voix auprès de l'Assemblée Nationale.
        </p>

        <div class="hero-search">
          <img src="../assets/Rechercher.gif" class="hero-search-icon" />
          <input
            v-model="searchQuery"
            type="text"
            placeholder="Rechercher un projet de loi, une thématique..."
            @keyup.enter="rechercherLoi"
          />
          <button @click="rechercherLoi" class="btn-hero-search">Rechercher</button>
        </div>

        <div class="hero-buttons">
          <a href="#lois" class="btn-explorer">
            Explorer les lois
          </a>
          <router-link to="/" class="btn-rejoindre">
            <img src="../assets/RejoinsLaPlateforme.png" class="btn-icon-lg" />
            Rejoindre la plateforme
          </router-link>
        </div>
      </div>

      <div class="hero-deco">
        <div class="hero-circle hc1"></div>
        <div class="hero-circle hc2"></div>
        <img src="../assets/elephant.png" class="hero-elephant-img" />
      </div>
    </section>

    <!-- FILTRES CATÉGORIES -->
    <section class="categories-bar">
      <div class="container">
        <button
          v-for="cat in categories"
          :key="cat.value"
          :class="['cat-btn', { active: categorieActive === cat.value }]"
          @click="filtrerParCategorie(cat.value)"
        >
          {{ cat.label }}
        </button>
      </div>
    </section>

    <!--  DERNIÈRES LOIS  -->
    <section id="lois" class="section-lois">
      <div class="container">
        <div class="section-header">
          <h2 class="section-title">
            <span class="title-bar"></span>
           Lois en Vigueur
          </h2>
          <p class="section-desc">Accédez aux lois en vigueur et restez informé des décisions législatives</p>
        </div>

        <div v-if="loadingLois" class="loading-state">
          <div class="spinner-large"></div>
          <p>Chargement des lois...</p>
        </div>

        <div v-else class="lois-grid">
          <div
            v-for="loi in loisFiltrees"
            :key="loi.id"
            class="loi-card"
            @click="voirDetailLoi(loi.id)"
          >
            <div class="loi-card-header">
              <span :class="['loi-statut', `statut-${loi.statut}`]">
                <img src="../assets/LoisStatut.png" class="statut-icon" />
                {{ statutLabel(loi.statut) }}
              </span>
              <span class="loi-categorie">{{ categorieLabel(loi.categorie) }}</span>
            </div>

            <h3 class="loi-titre">{{ loi.titre }}</h3>
            <p class="loi-desc">{{ loi.description?.substring(0, 100) }}...</p>

            <div class="loi-meta">
              <span>
                <img src="../assets/calendrier.png" class="meta-icon" />
                {{ formatDate(loi.date_depot) }}
              </span>
              <span>
                <img src="../assets/CommentaireAvis.png" class="meta-icon" />
                {{ loi.nb_commentaires || 0 }} avis
              </span>
            </div>

            <div class="loi-actions">
              <button class="btn-voir">
                <img src="../assets/Explorer.png" class="btn-icon" />
                Voir détails
              </button>
            </div>
          </div>
        </div>

        <div v-if="!loadingLois && loisFiltrees.length === 0" class="empty-state">
          <img src="../assets/Rechercher.gif" style="width:48px;opacity:0.4" />
          <p>Aucune loi trouvée pour cette catégorie.</p>
        </div>

        <div class="voir-plus" v-if="loisFiltrees.length >= limitLois && !loadingLois">
          <button class="btn-voir-plus" @click="voirPlusDeLois">
            Voir plus de lois
          </button>
        </div>
      </div>
    </section>

    <!--  SECTION LÉGISLATION  -->
    <section id="legislation" class="section-legislation">
      <div class="container">
        <div class="section-header">
          <h2 class="section-title">
            <span class="title-bar"></span>
            Actualités et activités législatives
          </h2>
          <p class="section-desc">Suivez les annonces officielles, événements parlementaires et évolutions des projets de loi</p>
        </div>

        <div v-if="actualites.length === 0 && loisEnDiscussion.length === 0" class="empty-state">
          <p>Aucune actualité en cours.</p>
        </div>

        <!-- NEW: Lois en Discussion -->
        <div v-if="loisEnDiscussion.length > 0" class="actualites-laws-grid mt-20">
          <div v-for="loi in loisEnDiscussion" :key="loi.id" class="actu-card law-card">
            <div class="actu-badge">Discussion Parlementaire</div>
            <h3 class="actu-titre">{{ loi.titre }}</h3>
            <p class="actu-desc">{{ loi.description }}</p>
            <div class="actu-meta">
              <span>📅 {{ formatDate(loi.date_depot) }}</span>
              <span class="tag-statut" :class="`statut-${loi.statut}`">{{ statutLabel(loi.statut) }}</span>
            </div>
            <router-link :to="`/loi/${loi.id}`" class="btn-lire">Participer au débat</router-link>
          </div>
        </div>

        <div class="actualites-grid">
          <!-- Actualités publiées par les parlementaires -->
          <div
            class="legis-card"
            v-for="actu in actualites"
            :key="'actu-'+actu.id"
          >
            <div class="legis-date">
              <img src="../assets/calendrier.png" class="meta-icon" />
              {{ formatDate(actu.date_creation) }}
            </div>
            <div class="legis-statut-row">
              <span class="legis-statut" style="background:#009A44;color:white;border-radius:4px;padding:4px 8px;font-size:11px;">Actualité Officielle</span>
              <span class="legis-cat" v-if="actu.loi_titre">{{ actu.loi_titre }}</span>
            </div>
            <h4 class="legis-titre">{{ actu.titre }}</h4>
            <p style="font-size:13px;color:#666;margin:6px 0;white-space:pre-line;">{{ actu.description }}</p>
            <div class="legis-actions">
              <button
                class="btn-commenter-loi"
                @click.stop="ouvrirCommentairesActualite(actu.id)"
              >
                <img src="../assets/CommentaireAvis.png" class="btn-icon" />
                Commenter ({{ actu.commentaires?.length || actu.nb_commentaires || 0 }})
              </button>
            </div>
            <!-- Zone commentaires actualité -->
            <div v-if="commentairesOuvertsActu === actu.id" class="petition-commentaires" style="margin-top:10px;">
              <div class="commentaires-liste">
                <div v-if="!actu.commentaires || actu.commentaires.length === 0" class="no-commentaire">Soyez le premier à commenter !</div>
                <div v-for="com in actu.commentaires" :key="com.id" class="commentaire-item">
                  <div class="com-avatar">{{ com.auteur_nom?.charAt(0)?.toUpperCase() || 'C' }}</div>
                  <div class="com-body">
                    <p class="com-auteur">{{ com.auteur_nom }}</p>
                    <p class="com-texte">{{ com.contenu }}</p>
                    <p class="com-date">{{ formatDate(com.date_creation) }}</p>
                  </div>
                </div>
              </div>
              <div v-if="isConnected" class="commentaire-form">
                <input v-model="nouveauCommentaireActu" type="text" placeholder="Écrire un commentaire..." class="commentaire-input" @keyup.enter="envoyerCommentaireActualite(actu.id)" />
                <button @click="envoyerCommentaireActualite(actu.id)" class="btn-envoyer-com" :disabled="!nouveauCommentaireActu.trim()">Envoyer</button>
              </div>
              <p v-else class="com-connexion-msg">Connectez-vous pour commenter</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- PÉTITIONS -->
<section id="petitions" class="section-petitions">
  <div class="container">

    <!-- Header -->
    <div class="section-header">
      <h2 class="section-title">
        <span class="title-bar"></span>
        Pétitions Citoyennes
      </h2>
      <p class="section-desc">Soutenez les causes qui vous tiennent à cœur</p>
      <!-- Bouton créer pétition -->
      <button
        v-if="isConnected"
        @click="showModalPetition = true"
        class="btn-creer-petition"
      >
        + Créer une pétition
      </button>
    </div>

    <!-- Loading -->
    <div v-if="loadingPetitions" class="loading-state">
      <div class="spinner-large"></div>
    </div>

    <!-- Liste pétitions -->
    <div v-else-if="petitions.length > 0" class="petitions-grid">
      <div
        v-for="petition in petitions"
        :key="petition.id"
        class="petition-card"
      >
        <!-- Header carte -->
        <div class="petition-card-header">
          <div class="petition-auteur-info">
            <div class="petition-avatar">
              {{ petition.createur_nom?.charAt(0)?.toUpperCase() || 'C' }}
            </div>
            <div>
              <p class="petition-auteur-nom">{{ petition.createur_nom || 'Citoyen' }}</p>
              <p class="petition-date">{{ formatDate(petition.date_creation) }}</p>
            </div>
          </div>
          <!-- Badge loi associée -->
          <span v-if="petition.loi_titre" class="petition-loi-badge">
            {{ petition.loi_titre }}
          </span>
        </div>

        <!-- Titre -->
        <h3 class="petition-titre">{{ petition.titre }}</h3>

        <!-- Description -->
        <p class="petition-description">
          {{ petition.description?.length > 120
            ? petition.description.substring(0, 120) + '...'
            : petition.description }}
        </p>

        <!-- Compteur signatures -->
        <div class="petition-signatures-count">
          <span class="sig-number">{{ petition.nombre_signatures || 0 }}</span>
          <span class="sig-text">signature{{ (petition.nombre_signatures || 0) > 1 ? 's' : '' }}</span>
          <div class="sig-bar-wrap">
            <div
              class="sig-bar-fill"
              :style="{ width: Math.min((petition.nombre_signatures || 0) * 2, 100) + '%' }"
            ></div>
          </div>
        </div>

        <div class="petition-divider"></div>

        <!-- Boutons actions -->
        <div class="petition-actions">
          <!-- Bouton signer -->
          <button
            v-if="isConnected"
            @click="signerPetition(petition)"
            :class="['btn-signer', { signed: petition.a_deja_signe }]"
          >
            {{ petition.a_deja_signe ? 'Signé' : 'Signer' }}
          </button>
          <button
            v-else
            @click="showModalConnexion = true"
            class="btn-signer"
          >
            Signer
          </button>

          <!-- Bouton commenter -->
          <button
            @click="toggleCommentaires(petition.id)"
            class="btn-commenter"
          >
            {{ petition.commentaires?.length || 0 }} Commentaire{{ (petition.commentaires?.length || 0) > 1 ? 's' : '' }}
          </button>

          <!-- Bouton Synthèse IA (parlementaire uniquement) -->
          <button
            v-if="roleUtilisateur === 'parlementaire' || roleUtilisateur === 'admin'"
            @click="synthese_petition(petition)"
            class="btn-commenter"
            style="background:#F47920;color:white;"
            :disabled="loadingSynthesePetition === petition.id"
          >
            {{ loadingSynthesePetition === petition.id ? '⏳ Analyse...' : '🤖 Synthèse IA' }}
          </button>
        </div>

        <!-- Section commentaires dépliable -->
        <div v-if="commentairesOuverts === petition.id" class="petition-commentaires">
          <div class="commentaires-liste">
            <div
              v-if="petition.commentaires?.length === 0"
              class="no-commentaire"
            >
              Aucun commentaire. Soyez le premier !
            </div>
            <div
              v-for="com in petition.commentaires"
              :key="com.id"
              class="commentaire-item"
            >
              <div class="com-avatar">
                {{ com.auteur_nom?.charAt(0)?.toUpperCase() || 'C' }}
              </div>
              <div class="com-body">
                <p class="com-auteur">{{ com.auteur_nom }}</p>
                <p class="com-texte">{{ com.contenu }}</p>
                <p class="com-date">{{ formatDate(com.date_creation) }}</p>
              </div>
            </div>
          </div>

          <!-- Zone écrire commentaire -->
          <div v-if="isConnected" class="commentaire-form">
            <input
              v-model="nouveauCommentairePetition"
              type="text"
              placeholder="Écrire un commentaire..."
              class="commentaire-input"
              @keyup.enter="envoyerCommentairePetition(petition.id)"
            />
            <button
              @click="envoyerCommentairePetition(petition.id)"
              class="btn-envoyer-com"
              :disabled="!nouveauCommentairePetition.trim()"
            >
              Envoyer
            </button>
          </div>
          <p v-else class="com-connexion-msg">
            Connectez-vous pour commenter
          </p>
        </div>

      </div>
    </div>

    <!-- Vide -->
    <div v-else class="empty-state">
      <p>Aucune pétition pour le moment.</p>
      <p v-if="isConnected" style="margin-top: 8px; font-size: 13px;">
        Soyez le premier à créer une pétition !
      </p>
    </div>

  </div>
</section>

<!--  MODAL CRÉER PÉTITION -->
<div v-if="showModalPetition" class="modal-overlay" @click="showModalPetition = false">
  <div class="modal-petition-box" @click.stop>
    <h3 class="modal-petition-title">Créer une pétition</h3>

    <div class="modal-petition-group">
      <label>Titre *</label>
      <input
        v-model="nouvellePetition.titre"
        type="text"
        placeholder="Titre de votre pétition"
        class="modal-petition-input"
      />
    </div>

    <div class="modal-petition-group">
      <label>Description *</label>
      <textarea
        v-model="nouvellePetition.description"
        placeholder="Décrivez votre pétition..."
        class="modal-petition-textarea"
        rows="4"
      ></textarea>
    </div>

    <div class="modal-petition-group">
      <label>Loi concernée (optionnel)</label>
      <select v-model="nouvellePetition.projet" class="modal-petition-input">
        <option value="">Aucune loi spécifique</option>
        <option v-for="loi in lois" :key="loi.id" :value="loi.id">
          {{ loi.titre }}
        </option>
      </select>
    </div>

    <p v-if="errorPetition" class="petition-error"> {{ errorPetition }}</p>
    <p v-if="successPetition" class="petition-success">{{ successPetition }}</p>

    <div class="modal-petition-actions">
      <button
        @click="creerPetition"
        class="btn-petition-submit"
        :disabled="loadingCreerPetition"
      >
        {{ loadingCreerPetition ? ' Création...' : 'Créer la pétition' }}
      </button>
      <button @click="showModalPetition = false" class="btn-petition-cancel">
        Annuler
      </button>
    </div>
  </div>
</div>
    <!-- SONDAGES -->
<section class="section-sondages">
  <div class="container">
    <div class="section-header">
      <h2 class="section-title">
        <span class="title-bar"></span>
        Sondages en Cours
      </h2>
      <p class="section-desc">Donnez votre opinion sur les projets de loi</p>
    </div>

    <div v-if="loadingSondages" class="loading-state">
      <div class="spinner-large"></div>
    </div>

    <div v-else class="sondages-list">
      <div v-for="sondage in sondages" :key="sondage.id" class="sondage-card-full">

        <!-- Header sondage -->
        <div class="sondage-header">
          <div class="sondage-meta">
            <span class="sondage-date">
              <img src="../assets/calendrier.png" class="meta-icon" />
              {{ formatDate(sondage.date_creation) }}
            </span>
            <span class="sondage-auteur">Par un Parlementaire</span>
          </div>

          <!-- Loi concernée -->
          <div v-if="sondage.loi_titre" class="sondage-loi-badge" @click="voirDetailLoi(sondage.loi_id)">
            Concernant : <strong>{{ sondage.loi_titre }}</strong>
            <span class="voir-loi">→ Voir la loi</span>
          </div>
        </div>

        <!-- Question -->
        <h3 class="sondage-question">{{ sondage.question }}</h3>

        <!-- Résultats barres -->
        <div class="sondage-results">
          <div class="result-row">
            <div class="result-label-wrap">
              <img src="../assets/Pour.png" class="vote-icon" />
              <span class="result-label pour">Pour</span>
            </div>
            <div class="result-bar">
              <div
                class="result-fill pour-fill"
                :style="{ width: getPourcentagePour(sondage) + '%' }"
              ></div>
            </div>
            <span class="result-pct">{{ getPourcentagePour(sondage) }}%</span>
            <span class="result-count">({{ sondage.pour || 0 }})</span>
          </div>
          <div class="result-row">
            <div class="result-label-wrap">
              <img src="../assets/Contre.png" class="vote-icon" />
              <span class="result-label contre">Contre</span>
            </div>
            <div class="result-bar">
              <div
                class="result-fill contre-fill"
                :style="{ width: getPourcentageContre(sondage) + '%' }"
              ></div>
            </div>
            <span class="result-pct">{{ getPourcentageContre(sondage) }}%</span>
            <span class="result-count">({{ sondage.contre || 0 }})</span>
          </div>
        </div>

        <!-- Simulation impact -->
        <div class="simulation-toggle">
          <button
            class="btn-simuler-toggle"
            @click="toggleSimulation(sondage.id)"
          >
            
            {{ simulationOuverte === sondage.id ? 'Fermer' : 'Simuler l\'impact avant de voter' }}
          </button>
        </div>

        <!-- Panneau simulation -->
        <div v-if="simulationOuverte === sondage.id" class="simulation-panel">
          <div class="sim-form">
            <div class="sim-group">
              <label>Je suis...</label>
              <select v-model="simProfil">
                <option value="etudiant">Étudiant</option>
                <option value="agriculteur"> Agriculteur</option>
                <option value="fonctionnaire"> Fonctionnaire</option>
                <option value="commercant"> Commerçant</option>
                <option value="parent">Parent</option>
                <option value="retraite"> Retraité</option>
                <option value="entrepreneur">Entrepreneur</option>
              </select>
            </div>
            <div class="sim-group">
              <label>Ma ville...</label>
              <select v-model="simVille">
                <option value="abidjan">Abidjan</option>
                <option value="bouake">Bouaké</option>
                <option value="yamoussoukro"> Yamoussoukro</option>
                <option value="daloa">Daloa</option>
                <option value="san_pedro">San-Pédro</option>
                <option value="korhogo">Korhogo</option>
                <option value="man"> Man</option>
                <option value="autre"> Autre</option>
              </select>
            </div>
            <button
              @click="lancerSimulationSondage(sondage.loi_id)"
              class="btn-lancer-sim"
              :disabled="loadingSimulation || !sondage.loi_id"
            >
              {{ loadingSimulation ? ' Analyse...' : ' Analyser l\'impact' }}
            </button>
          </div>

          <!-- Résultat simulation -->
          <div v-if="resultatSimulation" class="sim-result">
            <div class="sim-result-header">
              <img src="../assets/Bot.png" style="width:24px" />
              <span>Analyse IA — Impact personnalisé</span>
            </div>
            <p>{{ resultatSimulation }}</p>
          </div>

          <div v-if="loadingSimulation" class="sim-loading">
            <div class="spinner-large"></div>
            <p>Gemini analyse l'impact pour votre profil...</p>
          </div>
        </div>

        <!-- Boutons voter -->
        <!-- Boutons voter -->
        <div class="sondage-vote-section">
          <!-- Status message (optional, but good for clarity) -->
          <div v-if="sondage.mon_vote" class="deja-vote current-status">
            <img src="../assets/vote.png" class="meta-icon" />
            Votre choix actuel : <strong>{{ sondage.mon_vote === 'pour' ? 'POUR' : 'CONTRE' }}</strong>
          </div>

          <div class="vote-buttons">
            <button
              class="btn-vote-pour"
              :class="{ active: sondage.mon_vote === 'pour' }"
              @click="voter(sondage.id, 'pour')"
              :disabled="!isConnected"
            >
              <img src="../assets/Pour.png" class="btn-icon" />
              Pour
            </button>
            <button
              class="btn-vote-contre"
              :class="{ active: sondage.mon_vote === 'contre' }"
              @click="voter(sondage.id, 'contre')"
              :disabled="!isConnected"
            >
              <img src="../assets/Contre.png" class="btn-icon" />
              Contre
            </button>
          </div>

          <!-- Non connecté -->
          <p v-if="!isConnected" class="vote-info">
             Connectez-vous pour voter
          </p>
        </div>

      </div>
    </div>

    <div v-if="!loadingSondages && sondages.length === 0" class="empty-state">
      <p>Aucun sondage en cours.</p>
    </div>

  </div>
</section>
    <!--  PRÉOCCUPATIONS  -->
    <section  id='localite'    class="section-preoccupations">
      <div class="container">
        <div class="section-header">
          <h2 class="section-title">
            <span class="title-bar"></span>
            Partagez vos Préoccupations
          </h2>
          <p class="section-desc">Signalez un problème dans votre localité</p>
        </div>

        <div class="preoc-container">
          <div class="preoc-info">
            <h3>Votre localité a besoin de vous !</h3>
            <p>Signalez les problèmes de votre région et faites-les remonter aux parlementaires.</p>
          </div>

          <div class="preoc-form">
            <div v-if="!isConnected" class="preoc-locked">
              <img src="../assets/code.png" style="width:48px;opacity:0.5;margin-bottom:12px" />
              <p>Connectez-vous pour partager une préoccupation</p>
              <router-link to="/" class="btn-connexion-preoc">Se connecter</router-link>
            </div>

            <form v-else @submit.prevent="soumettrePreoccupation" class="preoc-form-inner">
              <div class="form-group">
                <label>Titre de votre préoccupation</label>
                <input v-model="preoccupation.titre" type="text" placeholder="Ex: Manque d'école dans notre village" required />
              </div>
              <div class="form-row">
                <div class="form-group">
                  <label>Localité</label>
                  <select v-model="preoccupation.localite" required>
                    <option value="">Choisir...</option>
                    <option value="abidjan">Abidjan</option>
                    <option value="bouake">Bouaké</option>
                    <option value="yamoussoukro">Yamoussoukro</option>
                    <option value="daloa">Daloa</option>
                    <option value="san_pedro">San-Pédro</option>
                    <option value="korhogo">Korhogo</option>
                    <option value="man">Man</option>
                    <option value="gagnoa">Gagnoa</option>
                    <option value="autre">Autre</option>
                  </select>
                </div>
                <div class="form-group">
                  <label>Catégorie</label>
                  <select v-model="preoccupation.categorie" required>
                    <option value="education">Éducation</option>
                    <option value="sante">Santé</option>
                    <option value="securite">Sécurité</option>
                    <option value="social">Social</option>
                    <option value="environnement">Environnement</option>
                    <option value="economie">Économie</option>
                    <option value="autre">Autre</option>
                  </select>
                </div>
              </div>
              <div class="form-group">
                <label>Description</label>
                <textarea v-model="preoccupation.description" rows="3" placeholder="Décrivez le problème..." required></textarea>
              </div>
              <p v-if="preocSuccess" class="success-msg">✅ Préoccupation envoyée avec succès !</p>
              <p v-if="preocError" class="error-msg">⚠️ {{ preocError }}</p>
              <button type="submit" class="btn-soumettre" :disabled="loadingPreoc">
                <img src="../assets/MainSignePetitions.png" class="btn-icon" />
                {{ loadingPreoc ? 'Envoi...' : 'Soumettre la préoccupation' }}
              </button>
            </form>
          </div>
        </div>
      </div>
    </section>

    <!--  CIVICBOT IA -->
    <section id="civicbot" class="section-civicbot">
      <div class="container civicbot-container">
        <div class="civicbot-text">
          <div class="civicbot-badge">🤖 Intelligence Artificielle</div>
          <h2 class="civicbot-title">CivicBot — Votre assistant législatif</h2>
          <p class="civicbot-desc">
            Posez vos questions sur les lois ivoiriennes en langage simple.
            Notre IA analyse les textes officiels et vous répond clairement.
          </p>
          <ul class="civicbot-features">
            <li>- Explique les lois en langage simple</li>
            <li>- Répond à vos questions juridiques</li>
            <li>- Simule l'impact d'une loi sur votre vie</li>
            <li>- Disponible 24h/24</li>
          </ul>
          <button class="btn-civicbot" @click="router.push('/chatbot')">
            Parler à CivicBot
          </button>
        </div>
        <div class="civicbot-demo">
          <div class="chat-demo">
            <div class="chat-msg bot">
              <span class="chat-avatar">🤖</span>
              <div class="chat-bubble">
                Bonjour ! Je suis CivicBot. Comment puis-je vous aider avec les lois ivoiriennes ?
              </div>
            </div>
            <div class="chat-msg user">
              <div class="chat-bubble">
                Qu'est-ce que la loi sur l'éducation ?
              </div>
              <span class="chat-avatar">👤</span>
            </div>
            <div class="chat-msg bot">
              <span class="chat-avatar">🤖</span>
              <div class="chat-bubble">
                Cette loi garantit à chaque enfant ivoirien le droit à une éducation gratuite jusqu'à 16 ans...
              </div>
            </div>
            <div class="chat-input-demo">
              <input type="text" placeholder="Posez votre question..." disabled />
              <button @click="requiertConnexion">Envoyer</button>
            </div>
          </div>
        </div>
      </div>
    </section>

           <!--  ASSISTANT VOCAL -->
<section id="assistant-vocal" class="section-civicbot">
  <div class="container civicbot-container">
    
    <div class="civicbot-text">
      <div class="civicbot-badge">🎤 Accessibilité & Inclusion</div>
      
      <h2 class="civicbot-title">Assistant Vocal — Parlez, on vous comprend</h2>
      
      <p class="civicbot-desc">
        Nous avons pensé à tous les citoyens, même ceux qui ne savent pas écrire.
        Grâce à notre assistant vocal, vous pouvez simplement parler dans votre langue,
        comme le dioula, et recevoir une réponse claire.
      </p>

      <ul class="civicbot-features">
        <li>- Parlez au lieu d’écrire</li>
        <li>- Disponible en langues locales</li>
        <li>- Comprend vos préoccupations facilement</li>
        <li>- Accessible à tous, sans barrière</li>
      </ul>

      <button class="btn-civicbot" @click="router.push('/assistant-vocal')">
        Parler avec l'assistant vocal
      </button>
    </div>

    <div class="civicbot-demo">
      <div class="chat-demo">
        
        <div class="chat-msg bot">
          <span class="chat-avatar">🎤</span>
          <div class="chat-bubble">
            Bonjour ! Vous pouvez parler en dioula ou en français. Je vous écoute 😊
          </div>
        </div>

        <div class="chat-msg user">
          <div class="chat-bubble">
            (message vocal en cours...)
          </div>
          <span class="chat-avatar">👤</span>
        </div>

        <div class="chat-msg bot">
          <span class="chat-avatar">🎤</span>
          <div class="chat-bubble">
            Merci ! J’ai bien compris votre préoccupation concernant votre localité.
          </div>
        </div>

        <div class="chat-input-demo">
          <input type="text" placeholder="🎤 Cliquez pour parler..." disabled />
          <button @click="router.push('/assistant-vocal')">Parler</button>
        </div>

      </div>
    </div>

  </div>
</section>
    <!--  COMMENT ÇA MARCHE -->
    <section class="section-howto">
      <div class="container">
        <h2 class="section-title text-center" style="color:white;justify-content:center;">
          Comment ça marche ?
        </h2>
        <div class="howto-grid">
          <div class="howto-step">
            <img src="../assets/Consulter.png" class="step-img" />
            <div class="step-number">01</div>
            <h3>Consultez les lois</h3>
            <p>Accédez gratuitement à tous les projets de loi et suivez leur évolution.</p>
          </div>
          <div class="howto-step">
            <img src="../assets/Exprimetoi.png" class="step-img" />
            <div class="step-number">02</div>
            <h3>Exprimez-vous</h3>
            <p>Commentez, votez et signez des pétitions pour faire entendre votre voix.</p>
          </div>
          <div class="howto-step">
            <img src="../assets/impact.png" class="step-img" />
            <div class="step-number">03</div>
            <h3>Impactez les décisions</h3>
            <p>Vos avis sont synthétisés et transmis aux parlementaires.</p>
          </div>
        </div>
      </div>
    </section>

    <!--  FOOTER  -->
    <footer class="footer">
      <div class="container footer-container">
        <div class="footer-col">
          <div class="footer-logo">
            <span class="logo-civic">Civic</span><span class="logo-tech">Tech CI</span>
          </div>
          <p class="footer-desc">Plateforme de transparence législative et participation citoyenne en Côte d'Ivoire.</p>
          <div class="footer-flag">
            <div class="ff-o"></div>
            <div class="ff-w"></div>
            <div class="ff-g"></div>
          </div>
        </div>
        <div class="footer-col">
          <h4>Navigation</h4>
          <ul>
            <li><a href="#">Accueil</a></li>
            <li><a href="#lois">Projets de Loi</a></li>
            <li><a href="#petitions">Pétitions</a></li>
            <li><a href="#legislation">Législation</a></li>
          </ul>
        </div>
        <div class="footer-col">
          <h4>Ressources</h4>
          <ul>
            <li><a href="#">Assemblée Nationale CI</a></li>
            <li><a href="#">Journal Officiel</a></li>
            <li><a href="#">À propos</a></li>
          </ul>
        </div>
        <div class="footer-col">
          <h4>Contact</h4>
          <ul>
              <li>📧 contact@civictech.ci</li>
            <li>📍 Abidjan, Côte d'Ivoire</li>
          </ul>
        </div>
      </div>
      <div class="footer-bottom">
        <p>© 2026 CivicTech CI — Tous droits réservés | Plateforme numérique pour la transparence et la participation citoyenne en Côte d’Ivoire</p>
      </div>
    </footer>

    <!-- Modal connexion requise -->
    <div v-if="showModalConnexion" class="modal-overlay" @click="showModalConnexion = false">
      <div class="modal-box" @click.stop>
        <img src="../assets/code.png" style="width:52px;margin-bottom:16px" />
        <h3>Connexion requise</h3>
        <p>Vous devez être connecté pour effectuer cette action.</p>
        <div class="modal-buttons">
          <router-link to="/" class="btn-modal-login">Se connecter</router-link>
          <button @click="showModalConnexion = false" class="btn-modal-cancel">Annuler</button>
        </div>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import api from '../services/api'




const commentairesOuvertsLoi = ref(null)
const nouveauCommentaireLoi = ref('')
const commentairesParLoi = ref({})          // { [loiId]: [commentaires] }
const loadingCommentairesLoi = ref({})     // { [loiId]: true/false }
const router = useRouter()
const authStore = useAuthStore()

function ouvrirCommentairesLoi(loiId) {
  if (!isConnected.value) {
    showModalConnexion.value = true
    return
  }

  commentairesOuvertsLoi.value = (commentairesOuvertsLoi.value === loiId) ? null : loiId

  if (commentairesOuvertsLoi.value === loiId && !commentairesParLoi.value[loiId]) {
    chargerCommentairesLoi(loiId)
  }
}

async function chargerCommentairesLoi(loiId) {
  loadingCommentairesLoi.value[loiId] = true
  try {
    const res = await api.get(`/commentaires/?projet=${loiId}`)
    commentairesParLoi.value[loiId] = res.data
  } catch (error) {
    console.error('Erreur chargement commentaires loi:', error)
    commentairesParLoi.value[loiId] = []
  } finally {
    loadingCommentairesLoi.value[loiId] = false
  }
}

async function envoyerCommentaireLoi(loiId) {
  if (!nouveauCommentaireLoi.value.trim()) return

  try {
    const res = await api.post('/commentaires/', {
      contenu: nouveauCommentaireLoi.value,
      projet: loiId
    })

    if (!commentairesParLoi.value[loiId]) commentairesParLoi.value[loiId] = []
    commentairesParLoi.value[loiId].unshift(res.data)
    nouveauCommentaireLoi.value = ''
  } catch (error) {
    console.error('Erreur envoi commentaire loi:', error)
  }
}

const isConnected = computed(() => authStore.isAuthenticated)
const username = computed(() => authStore.username)
const roleUtilisateur = computed(() => authStore.role || '')

const searchQuery = ref('')
const categorieActive = ref('tous')
const showModalConnexion = ref(false)

const lois = ref([])
const dernieresLois = ref([])
const loisEnDiscussion = ref([])  // lois avec statut depot/commission/vote
const actualites = ref([])         // Actualités publiées par parlementaires
const petitions = ref([])
const sondages = ref([])

// Variables actualités
const commentairesOuvertsActu = ref(null)
const nouveauCommentaireActu = ref('')

// Variables synthèse pétition (parlementaire)
const loadingSynthesePetition = ref(null)
const synthesePetitionResultats = ref({})

const loadingLois = ref(true)
const loadingPetitions = ref(true)
const loadingSondages = ref(true)
const loadingPreoc = ref(false)
const preocSuccess = ref(false)
const preocError = ref('')

const preoccupation = ref({
  titre: '', localite: '', categorie: 'education', description: ''
})

const categories = [
  { value: 'tous', label: 'Toutes' },
  { value: 'gouvernance', label: 'Gouvernance & Institutions' },
  { value: 'economie', label: 'Économie & Finances' },
  { value: 'social', label: 'Affaires Sociales & Famille' },
  { value: 'sante', label: 'Santé Publique' },
  { value: 'education', label: 'Éducation & Enseignement' },
  { value: 'securite', label: 'Justice & Sécurité' },
  { value: 'environnement', label: 'Environnement & Ressources' },
  { value: 'autre', label: 'Autre' }
]

const limitLois = ref(6)

async function rechercherLoi() { 
  if (!searchQuery.value.trim()) return;
  
  loadingLois.value = true;
  try {
    const res = await api.get(`/recherche/?q=${searchQuery.value}`);
    // Mettre à jour les lois et pétitions avec les résultats de recherche
    lois.value = res.data.lois;
    petitions.value = res.data.petitions;
    
    categorieActive.value = 'tous';
    limitLois.value = lois.value.length;
  } catch (error) {
    console.error('Erreur recherche:', error);
  } finally {
    loadingLois.value = false;
  }
}

function voirPlusDeLois() {
  limitLois.value += 6;
}

const loisFiltrees = computed(() => {
  let result = lois.value
  
  // Par défaut (si pas de recherche), on ne montre que les lois adoptées ou promulguées
  if (!searchQuery.value) {
    result = result.filter(l => ['adopte', 'promulgue'].includes(l.statut))
  }

  if (categorieActive.value !== 'tous') {
    result = result.filter(l => l.categorie === categorieActive.value)
  }
  
  return result.slice(0, limitLois.value)
})


// Variables simulation
const simulationOuverte = ref(null)
const simProfil = ref('etudiant')
const simVille = ref('abidjan')
const loadingSimulation = ref(false)
const resultatSimulation = ref('')

// Ouvrir/fermer simulation
function toggleSimulation(sondageId) {
  if (simulationOuverte.value === sondageId) {
    simulationOuverte.value = null
    resultatSimulation.value = ''
  } else {
    simulationOuverte.value = sondageId
    resultatSimulation.value = ''
  }
}

async function lancerSimulationSondage(loiId) {
  if (!loiId) {
    alert('Aucune loi associée à ce sondage !')
    return
  }
  loadingSimulation.value = true
  resultatSimulation.value = ''
  try {
    const res = await api.post(`/gemini/impact/${loiId}/`, {
      profil: simProfil.value,  
      ville: simVille.value     
    })

    resultatSimulation.value = res.data.simulation
  } catch (error) {
    console.error(error)
    resultatSimulation.value = 'Erreur lors de la simulation.'
  } finally {
    loadingSimulation.value = false
  }
}





// Voter
async function voter(sondageId, choix) {
  if (!isConnected.value) {
    showModalConnexion.value = true
    return
  }
  try {
    const res = await api.post(`/sondages/${sondageId}/voter/`, { choix })
    // Mettre à jour localement
    const index = sondages.value.findIndex(s => s.id === sondageId)
    if (index !== -1) {
      sondages.value[index].pour = res.data.pour
      sondages.value[index].contre = res.data.contre
      sondages.value[index].mon_vote = res.data.mon_vote
    }
  } catch (error) {
    if (error.response?.data?.error) {
      alert(error.response.data.error)
    }
  }
}
async function chargerDonnees() {
  try {
    const [loisRes, petitionsRes, sondagesRes, actuRes] = await Promise.all([
      api.get('/lois/'),
      api.get('/petitions/'),
      api.get('/sondages/'),
      api.get('/actualites/'),
    ])
    lois.value = loisRes.data
    // Actualités législatives : uniquement les lois en cours (pas adoptées ni rejetées)
    const STATUTS_ACTIFS = ['en_discussion', 'depot', 'commission', 'vote']
    loisEnDiscussion.value = loisRes.data.filter(l => STATUTS_ACTIFS.includes(l.statut))
    dernieresLois.value = loisRes.data.slice(0, 4)
    petitions.value = petitionsRes.data
    sondages.value = sondagesRes.data
    actualites.value = actuRes.data
  } catch (error) {
    console.error('Erreur chargement:', error)
  } finally {
    loadingLois.value = false
    loadingPetitions.value = false
    loadingSondages.value = false
  }
}

function soumettrePreoccupation() {
  loadingPreoc.value = true
  preocSuccess.value = false
  preocError.value = ''
  try {
    api.post('/preoccupations/', preoccupation.value)
      .then(() => {
        preocSuccess.value = true
        preoccupation.value = { titre: '', localite: '', categorie: 'education', description: '' }
      })
      .catch(_error => {
        console.error(_error)
        preocError.value = 'Erreur lors de l\'envoi. Veuillez réessayer.'
      })
      .finally(() => {
        loadingPreoc.value = false
      })
  } catch (error) {
    console.error(error)
  }
}

function filtrerParCategorie(cat) { categorieActive.value = cat }
function voirDetailLoi(loiId) { router.push(`/lois/${loiId}`) }
function requiertConnexion() { if (!isConnected.value) showModalConnexion.value = true }
function seDeconnecter() { authStore.deconnexion(); router.push('/') }

function statutLabel(statut) {
  const labels = { en_discussion: 'En discussion', depot: 'Dépôt', commission: 'En Commission', vote: 'En Vote', adopte: 'Adopté', rejete: 'Rejeté', promulgue: 'Promulgué' }
  return labels[statut] || statut
}

function categorieLabel(cat) {
  const c = categories.find(x => x.value === cat)
  return c ? c.label : cat
}

function formatDate(date) {
  if (!date) return ''
  return new Date(date).toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' })
}

function getPourcentagePour(sondage) {
  const total = (sondage.pour || 0) + (sondage.contre || 0)
  return total === 0 ? 50 : Math.round((sondage.pour / total) * 100)
}

function getPourcentageContre(sondage) {
  const total = (sondage.pour || 0) + (sondage.contre || 0)
  return total === 0 ? 50 : Math.round((sondage.contre / total) * 100)
}

onMounted(() => chargerDonnees())


// Variables pétitions 
const showModalPetition = ref(false)
const loadingCreerPetition = ref(false)
const errorPetition = ref('')
const successPetition = ref('')
const commentairesOuverts = ref(null)
const nouveauCommentairePetition = ref('')

const nouvellePetition = ref({
  titre: '',
  description: '',
  projet: ''
})

// Fonctions pétitions 

async function signerPetition(petition) {
  if (!isConnected.value) {
    showModalConnexion.value = true
    return
  }
  try {
    const res = await api.post(`/petitions/${petition.id}/signer/`)
    //  Mettre à jour localement
    const index = petitions.value.findIndex(p => p.id === petition.id)
    if (index !== -1) {
      petitions.value[index].nombre_signatures = res.data.nb_signatures
      petitions.value[index].a_deja_signe = res.data.a_signe
    }
  } catch (error) {
    console.error('Erreur signature:', error)
  }
}

function toggleCommentaires(petitionId) {
  commentairesOuverts.value = commentairesOuverts.value === petitionId ? null : petitionId
}

async function envoyerCommentairePetition(petitionId) {
  if (!nouveauCommentairePetition.value.trim()) return
  try {
    const res = await api.post(`/petitions/${petitionId}/commenter/`, {
      contenu: nouveauCommentairePetition.value
    })
    // Ajouter commentaire localement
    const index = petitions.value.findIndex(p => p.id === petitionId)
    if (index !== -1) {
      if (!petitions.value[index].commentaires) {
        petitions.value[index].commentaires = []
      }
      petitions.value[index].commentaires.push(res.data.commentaire)
    }
    nouveauCommentairePetition.value = ''
  } catch (error) {
    console.error('Erreur commentaire:', error)
  }
}

// Actualités
function ouvrirCommentairesActualite(actuId) {
  commentairesOuvertsActu.value = commentairesOuvertsActu.value === actuId ? null : actuId
}

async function envoyerCommentaireActualite(actuId) {
  if (!nouveauCommentaireActu.value.trim()) return
  try {
    const res = await api.post(`/actualites/${actuId}/commenter/`, {
      contenu: nouveauCommentaireActu.value
    })
    const index = actualites.value.findIndex(a => a.id === actuId)
    if (index !== -1) {
      if (!actualites.value[index].commentaires) {
        actualites.value[index].commentaires = []
      }
      actualites.value[index].commentaires.push(res.data.commentaire)
    }
    nouveauCommentaireActu.value = ''
  } catch (error) {
    console.error('Erreur actualité comm:', error)
  }
}

async function creerPetition() {
  errorPetition.value = ''
  successPetition.value = ''

  if (!nouvellePetition.value.titre || !nouvellePetition.value.description) {
    errorPetition.value = 'Le titre et la description sont obligatoires.'
    return
  }

  loadingCreerPetition.value = true
  try {
    const data = {
      titre: nouvellePetition.value.titre,
      description: nouvellePetition.value.description,
    }
    if (nouvellePetition.value.projet) {
      data.projet = nouvellePetition.value.projet
    }

    await api.post('/petitions/', data)
    successPetition.value = 'Pétition créée avec succès !'
    nouvellePetition.value = { titre: '', description: '', projet: '' }

    // Recharger les pétitions
    const res = await api.get('/petitions/')
    petitions.value = res.data

    setTimeout(() => {
      showModalPetition.value = false
      successPetition.value = ''
    }, 2000)

  } catch (error) {
    errorPetition.value = error.response?.data?.error || 'Erreur lors de la création.'
  } finally {
    loadingCreerPetition.value = false
  }
}
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;800&family=DM+Sans:wght@300;400;500;600;700&display=swap');

* { box-sizing: border-box; margin: 0; padding: 0; }
.home { font-family: 'DM Sans', sans-serif; background: #f8f9fa; }
.container { max-width: 1200px; margin: 0 auto; padding: 0 24px; }

/* Icônes */
.menu-icon { width: 16px; height: 16px; object-fit: contain; opacity: 0.7; }
.btn-icon { width: 16px; height: 16px; object-fit: contain; }
.btn-icon-lg { width: 20px; height: 20px; object-fit: contain; }
.meta-icon { width: 14px; height: 14px; object-fit: contain; }
.cat-icon { width: 18px; height: 18px; object-fit: contain; }
.statut-icon { width: 12px; height: 12px; object-fit: contain; }
.vote-icon { width: 18px; height: 18px; object-fit: contain; }
.step-img { width: 48px; height: 48px; object-fit: contain; margin-bottom: 12px; }
.chat-avatar-img { width: 32px; height: 32px; object-fit: contain; flex-shrink: 0; border-radius: 50%; }
.hero-elephant-img { position: absolute; right: 60px; top: 50%; transform: translateY(-50%); width: 160px; opacity: 0.2; }
.search-icon { width: 18px; height: 18px; object-fit: contain; opacity: 0.5; }
.hero-search-icon { width: 20px; height: 20px; object-fit: contain; opacity: 0.5; }

/*  NAVBAR  */
.navbar {
  background: #ffffff;
  box-shadow: 0 2px 20px rgba(0,0,0,0.08);
  position: sticky; top: 0; z-index: 100;
  border-bottom: 3px solid #F47920;
}

.nav-container {
  max-width: 1200px; margin: 0 auto; padding: 0 24px;
  height: 65px; display: flex; align-items: center; gap: 20px;
}

.nav-logo { font-family: 'Playfair Display', serif; font-size: 22px; font-weight: 800; flex-shrink: 0; }
.logo-civic { color: #F47920; }
.logo-tech { color: #009A44; }

.nav-menu { display: flex; list-style: none; gap: 2px; flex: 1; }

.nav-link {
  padding: 8px 12px; border-radius: 8px; text-decoration: none;
  font-size: 13px; font-weight: 500; color: #555;
  transition: all 0.2s; display: flex; align-items: center; gap: 6px;
}

.nav-link:hover, .nav-link.active { background: #FFF3E0; color: #F47920; }
.nav-link:hover .menu-icon, .nav-link.active .menu-icon { opacity: 1; }

.nav-search {
  display: flex; align-items: center; background: #f5f5f5;
  border-radius: 50px; padding: 6px 6px 6px 14px; gap: 6px;
  border: 2px solid transparent; transition: all 0.3s;
}

.nav-search:focus-within { border-color: #F47920; background: #fff; }
.nav-search input { border: none; background: transparent; outline: none; font-size: 13px; width: 160px; font-family: 'DM Sans', sans-serif; }

.btn-search {
  background: #F47920; border: none; border-radius: 50px;
  padding: 6px 14px; cursor: pointer; font-size: 13px;
  color: white; font-weight: 600; font-family: 'DM Sans', sans-serif;
}

.nav-auth { display: flex; gap: 8px; align-items: center; flex-shrink: 0; }
.nav-username {
  font-size: 13px;
  font-weight: 600;
  color: #555;
  display: flex;
  align-items: center;
  gap: 6px;
  text-decoration: none;
  padding: 8px 14px;
  border-radius: 50px;
  transition: all 0.3s;
  cursor: pointer;
}

.nav-username:hover {
  background: #FFF3E0;
  color: #F47920;
}

.btn-connexion {
  padding: 8px 16px; border: 2px solid #F47920; border-radius: 50px;
  color: #F47920; font-size: 13px; font-weight: 600; text-decoration: none;
  cursor: pointer; background: transparent; transition: all 0.3s;
  font-family: 'DM Sans', sans-serif;
}
.btn-connexion:hover { background: #F47920; color: white; }

.btn-inscription {
  padding: 8px 16px; background: #F47920; border: 2px solid #F47920;
  border-radius: 50px; color: white; font-size: 13px; font-weight: 600;
  text-decoration: none; transition: all 0.3s; display: flex; align-items: center; gap: 6px;
}
.btn-inscription:hover { background: #e06010; }

/* HERO */
.hero {
  background: linear-gradient(135deg, #0d1b2a 0%, #1a2f4a 60%, #0d2818 100%);
  min-height: 500px; display: flex; align-items: center;
  padding: 80px 24px; position: relative; overflow: hidden;
}

.hero-content { max-width: 1200px; margin: 0 auto; width: 100%; position: relative; z-index: 2; }

.hero-badge {
  display: inline-block; background: rgba(244,121,32,0.15);
  border: 1px solid rgba(244,121,32,0.4); color: #F47920;
  padding: 6px 16px; border-radius: 50px; font-size: 13px;
  font-weight: 600; margin-bottom: 20px;
}

.hero-title { font-family: 'Playfair Display', serif; font-size: 56px; font-weight: 800; color: #fff; line-height: 1.1; margin-bottom: 20px; max-width: 600px; }
.hero-title-accent { color: #F47920; }
.hero-subtitle { font-size: 16px; color: rgba(255,255,255,0.7); line-height: 1.7; margin-bottom: 32px; max-width: 550px; }

.hero-search {
  display: flex; background: white; border-radius: 14px;
  padding: 6px 6px 6px 16px; max-width: 560px; margin-bottom: 24px;
  box-shadow: 0 8px 30px rgba(0,0,0,0.2); align-items: center; gap: 10px;
}

.hero-search input { flex: 1; border: none; outline: none; font-size: 15px; font-family: 'DM Sans', sans-serif; }
.btn-hero-search { background: #F47920; color: white; border: none; border-radius: 10px; padding: 12px 24px; font-size: 14px; font-weight: 600; cursor: pointer; font-family: 'DM Sans', sans-serif; }

.hero-buttons { display: flex; gap: 14px; flex-wrap: wrap; }

.btn-explorer {
  padding: 13px 26px; background: #F47920; color: white;
  border: none; border-radius: 12px; font-size: 14px; font-weight: 600;
  text-decoration: none; transition: all 0.3s; display: flex; align-items: center; gap: 8px;
}
.btn-explorer:hover { background: #e06010; transform: translateY(-2px); }

.btn-rejoindre {
  padding: 13px 26px; background: transparent; color: white;
  border: 2px solid rgba(255,255,255,0.4); border-radius: 12px;
  font-size: 14px; font-weight: 600; text-decoration: none;
  transition: all 0.3s; display: flex; align-items: center; gap: 8px;
}
.btn-rejoindre:hover { border-color: #009A44; color: #009A44; }

.hero-deco { position: absolute; right: 0; top: 0; bottom: 0; width: 40%; pointer-events: none; }
.hero-circle { position: absolute; border-radius: 50%; }
.hc1 { width: 400px; height: 400px; top: -100px; right: -100px; background: radial-gradient(circle, rgba(244,121,32,0.15) 0%, transparent 70%); }
.hc2 { width: 250px; height: 250px; bottom: -50px; right: 100px; background: radial-gradient(circle, rgba(0,154,68,0.12) 0%, transparent 70%); }

/* CATEGORIES  */
.categories-bar {
  background: white; border-bottom: 1px solid #eee;
  padding: 14px 0; position: sticky; top: 65px; z-index: 90;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
}

.categories-bar .container { display: flex; gap: 10px; overflow-x: auto; scrollbar-width: none; }

.cat-btn {
  padding: 8px 16px; background: #f5f5f5; border: 2px solid transparent;
  border-radius: 50px; font-size: 13px; font-weight: 500; color: #555;
  cursor: pointer; white-space: nowrap; transition: all 0.3s;
  font-family: 'DM Sans', sans-serif; display: flex; align-items: center; gap: 6px;
}
.cat-btn:hover { background: #FFF3E0; color: #F47920; }
.cat-btn.active { background: #F47920; color: white; border-color: #F47920; }
.cat-btn.active .cat-icon { filter: brightness(0) invert(1); }

/* SECTIONS  */
.section-lois { padding: 70px 0; background: #f8f9fa; }
.section-legislation { padding: 70px 0; background: white; }
.section-petitions { padding: 70px 0; background: #f8f9fa; }
.section-sondages { padding: 70px 0; background: white; }
.section-preoccupations { padding: 70px 0; background: #f0f7f0; }
.section-civicbot { padding: 80px 0; background: linear-gradient(135deg, #0d1b2a, #1a2f4a); }
.section-howto { padding: 70px 0; background: linear-gradient(135deg, #0d1b2a, #1a2f4a); }

.section-header { margin-bottom: 40px; }
.section-title { font-family: 'Playfair Display', serif; font-size: 32px; font-weight: 700; color: #1A1A2E; margin-bottom: 8px; display: flex; align-items: center; gap: 12px; }
.title-bar { display: inline-block; width: 4px; height: 32px; background: #F47920; border-radius: 2px; flex-shrink: 0; }
.section-desc { color: #888; font-size: 14px; }

/*  LOIS GRID */
.lois-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; margin-bottom: 30px; }

.loi-card {
  background: white; border-radius: 16px; padding: 22px;
  box-shadow: 0 2px 15px rgba(0,0,0,0.06); border: 2px solid transparent;
  cursor: pointer; transition: all 0.3s;
}
.loi-card:hover { border-color: #F47920; transform: translateY(-4px); box-shadow: 0 8px 30px rgba(244,121,32,0.15); }

.loi-card-header { display: flex; gap: 8px; margin-bottom: 12px; flex-wrap: wrap; }

.loi-statut { padding: 4px 10px; border-radius: 50px; font-size: 11px; font-weight: 600; display: flex; align-items: center; gap: 4px; }
.statut-depot { background: #FFF3E0; color: #F47920; }
.statut-commission { background: #E3F2FD; color: #1565C0; }
.statut-vote { background: #F3E5F5; color: #7B1FA2; }
.statut-adopte { background: #E8F5E9; color: #2E7D32; }
.statut-promulgue { background: #E8F5E9; color: #27ae60; border: 1px solid #27ae60; }
.statut-rejete { background: #FFEBEE; color: #C62828; }

.loi-categorie { padding: 4px 10px; background: #f5f5f5; border-radius: 50px; font-size: 11px; color: #777; }
.loi-titre { font-size: 15px; font-weight: 700; color: #1A1A2E; margin-bottom: 8px; line-height: 1.4; }
.loi-desc { font-size: 13px; color: #888; line-height: 1.5; margin-bottom: 14px; }
.loi-meta { display: flex; gap: 14px; font-size: 12px; color: #aaa; margin-bottom: 14px; }
.loi-meta span { display: flex; align-items: center; gap: 4px; }
.loi-actions { display: flex; gap: 8px; }

.btn-voir { flex: 1; padding: 9px; background: #F47920; color: white; border: none; border-radius: 8px; font-size: 12px; font-weight: 600; cursor: pointer; font-family: 'DM Sans', sans-serif; transition: all 0.3s; display: flex; align-items: center; justify-content: center; gap: 6px; }
.btn-voir:hover { background: #e06010; }

.btn-commenter { padding: 9px 12px; background: #f5f5f5; color: #555; border: none; border-radius: 8px; font-size: 12px; cursor: pointer; font-family: 'DM Sans', sans-serif; transition: all 0.3s; display: flex; align-items: center; gap: 6px; }
.btn-commenter:hover { background: #E8F5E9; color: #009A44; }

.voir-plus { text-align: center; }
.btn-voir-plus { padding: 13px 30px; background: transparent; border: 2px solid #F47920; color: #F47920; border-radius: 50px; font-size: 14px; font-weight: 600; cursor: pointer; font-family: 'DM Sans', sans-serif; transition: all 0.3s; display: inline-flex; align-items: center; gap: 8px; }
.btn-voir-plus:hover { background: #F47920; color: white; }

/* LÉGISLATION */
.legislation-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 20px; }

.legis-card { background: #f8f9fa; border-radius: 14px; padding: 22px; border-left: 4px solid #F47920; transition: all 0.3s; }
.legis-card:hover { box-shadow: 0 6px 20px rgba(0,0,0,0.08); }
.legis-date { font-size: 12px; color: #aaa; margin-bottom: 8px; display: flex; align-items: center; gap: 4px; }
.legis-titre { font-size: 15px; font-weight: 700; color: #1A1A2E; margin-bottom: 10px; line-height: 1.4; }
.legis-statut-row { display: flex; gap: 8px; margin-bottom: 10px; }
.legis-statut { padding: 3px 10px; border-radius: 50px; font-size: 11px; font-weight: 600; }
.legis-cat { padding: 3px 10px; background: #eee; border-radius: 50px; font-size: 11px; color: #777; }
.legis-desc { font-size: 13px; color: #888; margin-bottom: 14px; line-height: 1.5; }
.btn-legis { background: transparent; border: none; color: #F47920; font-size: 13px; font-weight: 600; cursor: pointer; padding: 0; font-family: 'DM Sans', sans-serif; }


/* PÉTITIONS  */
.section-petitions {
  padding: 60px 0;
  background: #ffffff;
}

.btn-creer-petition {
  padding: 10px 20px;
  background: #1a1a2e;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  font-family: 'DM Sans', sans-serif;
  transition: all 0.2s ease;
  margin-top: 12px;
}

.btn-creer-petition:hover {
  background: #0d1b2a;
}

.petitions-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}

/* CARTE PÉTITION */
.petition-card {
  background: white;
  border-radius: 14px;
  padding: 22px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
  border: 1px solid #ebebeb;
  transition: box-shadow 0.3s ease;
}

.petition-card:hover {
  box-shadow: 0 6px 20px rgba(0,0,0,0.10);
}

/* Header */
.petition-card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 14px;
  flex-wrap: wrap;
  gap: 8px;
}

.petition-auteur-info {
  display: flex;
  align-items: center;
  gap: 10px;
}

.petition-avatar {
  width: 36px;
  height: 36px;
  background: #1a1a2e;
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 700;
  flex-shrink: 0;
}

.petition-auteur-nom {
  font-size: 13px;
  font-weight: 700;
  color: #1a1a2e;
}

.petition-date {
  font-size: 11px;
  color: #aaa;
  margin-top: 2px;
}

.petition-loi-badge {
  font-size: 11px;
  background: #f5f5f5;
  color: #666;
  padding: 4px 10px;
  border-radius: 6px;
  font-weight: 500;
  max-width: 180px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* Titre + Description */
.petition-titre {
  font-size: 15px;
  font-weight: 700;
  color: #1a1a2e;
  margin-bottom: 8px;
  line-height: 1.4;
}

.petition-description {
  font-size: 13px;
  color: #666;
  line-height: 1.5;
  margin-bottom: 16px;
}

/* Signatures */
.petition-signatures-count {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 14px;
}

.sig-number {
  font-size: 20px;
  font-weight: 800;
  color: #1a1a2e;
}

.sig-text {
  font-size: 12px;
  color: #888;
  flex: 1;
}

.sig-bar-wrap {
  flex: 2;
  height: 6px;
  background: #f0f0f0;
  border-radius: 50px;
  overflow: hidden;
}

.sig-bar-fill {
  height: 100%;
  background: #1a1a2e;
  border-radius: 50px;
  transition: width 0.6s ease;
}

.petition-divider {
  height: 1px;
  background: #f0f0f0;
  margin-bottom: 14px;
}

/* Actions */
.petition-actions {
  display: flex;
  gap: 10px;
  margin-bottom: 0;
}

.btn-signer {
  flex: 1;
  padding: 9px;
  background: #f8f9fa;
  color: #1a1a2e;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  font-family: 'DM Sans', sans-serif;
  transition: all 0.2s ease;
}

.btn-signer:hover {
  background: #1a1a2e;
  color: white;
  border-color: #1a1a2e;
}

.btn-signer.signed {
  background: #1a1a2e;
  color: white;
  border-color: #1a1a2e;
}

.btn-commenter {
  flex: 1;
  padding: 9px;
  background: #f8f9fa;
  color: #666;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  font-family: 'DM Sans', sans-serif;
  transition: all 0.2s ease;
}

.btn-commenter:hover {
  background: #eee;
  color: #1a1a2e;
}

/* Commentaires */
.petition-commentaires {
  margin-top: 14px;
  border-top: 1px solid #f0f0f0;
  padding-top: 14px;
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(-4px); }
  to { opacity: 1; transform: translateY(0); }
}

.commentaires-liste {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 12px;
  max-height: 200px;
  overflow-y: auto;
}

.no-commentaire {
  text-align: center;
  font-size: 13px;
  color: #bbb;
  padding: 10px 0;
}

.commentaire-item {
  display: flex;
  gap: 8px;
  align-items: flex-start;
}

.com-avatar {
  width: 28px;
  height: 28px;
  background: #f0f0f0;
  color: #555;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 11px;
  font-weight: 700;
  flex-shrink: 0;
}

.com-body {
  flex: 1;
  background: #f8f9fa;
  border-radius: 8px;
  padding: 8px 12px;
}

.com-auteur {
  font-size: 12px;
  font-weight: 700;
  color: #1a1a2e;
  margin-bottom: 2px;
}

.com-texte {
  font-size: 13px;
  color: #555;
  line-height: 1.4;
}

.com-date {
  font-size: 10px;
  color: #bbb;
  margin-top: 4px;
}

/* Zone écrire */
.commentaire-form {
  display: flex;
  gap: 8px;
}

.commentaire-input {
  flex: 1;
  padding: 9px 12px;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 13px;
  outline: none;
  font-family: 'DM Sans', sans-serif;
  transition: border-color 0.2s;
}

.commentaire-input:focus {
  border-color: #1a1a2e;
}

.btn-envoyer-com {
  padding: 9px 16px;
  background: #1a1a2e;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  font-family: 'DM Sans', sans-serif;
  white-space: nowrap;
}

.btn-envoyer-com:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.com-connexion-msg {
  text-align: center;
  font-size: 12px;
  color: #aaa;
  padding: 8px 0;
}

/*  MODAL PÉTITION  */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  backdrop-filter: blur(4px);
}

.modal-petition-box {
  background: white;
  border-radius: 16px;
  padding: 28px;
  width: 90%;
  max-width: 480px;
  box-shadow: 0 20px 50px rgba(0,0,0,0.2);
  max-height: 90vh;
  overflow-y: auto;
}

.modal-petition-title {
  font-size: 18px;
  font-weight: 700;
  color: #1a1a2e;
  margin-bottom: 20px;
}

.modal-petition-group {
  margin-bottom: 16px;
}

.modal-petition-group label {
  display: block;
  font-size: 12px;
  font-weight: 600;
  color: #555;
  margin-bottom: 6px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.modal-petition-input,
.modal-petition-textarea {
  width: 100%;
  padding: 10px 14px;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 14px;
  outline: none;
  font-family: 'DM Sans', sans-serif;
  transition: border-color 0.2s;
}

.modal-petition-input:focus,
.modal-petition-textarea:focus {
  border-color: #1a1a2e;
}

.modal-petition-textarea {
  resize: vertical;
}

.petition-error {
  color: #e53e3e;
  font-size: 13px;
  margin-bottom: 10px;
  padding: 8px 12px;
  background: #fff5f5;
  border-radius: 6px;
  border-left: 3px solid #e53e3e;
}

.petition-success {
  color: #2e7d32;
  font-size: 13px;
  margin-bottom: 10px;
  padding: 8px 12px;
  background: #f0fff4;
  border-radius: 6px;
  border-left: 3px solid #2e7d32;
}

.modal-petition-actions {
  display: flex;
  gap: 10px;
  margin-top: 20px;
}

.btn-petition-submit {
  flex: 1;
  padding: 11px;
  background: #1a1a2e;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  font-family: 'DM Sans', sans-serif;
  transition: all 0.2s;
}

.btn-petition-submit:hover:not(:disabled) {
  background: #0d1b2a;
}

.btn-petition-submit:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-petition-cancel {
  padding: 11px 20px;
  background: #f5f5f5;
  color: #555;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  font-family: 'DM Sans', sans-serif;
}




/*  PRÉOCCUPATIONS */
.preoc-container { display: grid; grid-template-columns: 1fr 2fr; gap: 40px; align-items: start; }

.preoc-info h3 { font-family: 'Playfair Display', serif; font-size: 22px; color: #1A1A2E; margin-bottom: 12px; }
.preoc-info p { font-size: 14px; color: #888; line-height: 1.7; margin-bottom: 16px; }
.preoc-list { list-style: none; display: flex; flex-direction: column; gap: 10px; }
.preoc-list li { display: flex; align-items: center; gap: 8px; font-size: 14px; color: #555; }

.preoc-form { background: white; border-radius: 16px; padding: 28px; box-shadow: 0 4px 20px rgba(0,0,0,0.08); }

.preoc-locked { text-align: center; padding: 30px; }
.preoc-locked p { font-size: 14px; color: #888; margin-bottom: 16px; }

.btn-connexion-preoc { padding: 11px 28px; background: #F47920; color: white; border-radius: 50px; text-decoration: none; font-size: 14px; font-weight: 600; }

.preoc-form-inner { display: flex; flex-direction: column; gap: 14px; }

.form-group { display: flex; flex-direction: column; gap: 6px; }
.form-group label { font-size: 11px; font-weight: 600; color: #555; text-transform: uppercase; letter-spacing: 0.5px; }
.form-group input, .form-group select, .form-group textarea { padding: 12px 14px; border: 2px solid #eee; border-radius: 10px; font-size: 14px; outline: none; font-family: 'DM Sans', sans-serif; transition: border-color 0.3s; }
.form-group input:focus, .form-group select:focus, .form-group textarea:focus { border-color: #F47920; }
.form-group textarea { resize: vertical; }
.form-row { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }

.btn-soumettre { padding: 13px; background: #009A44; color: white; border: none; border-radius: 12px; font-size: 14px; font-weight: 600; cursor: pointer; font-family: 'DM Sans', sans-serif; transition: all 0.3s; display: flex; align-items: center; justify-content: center; gap: 8px; }
.btn-soumettre:hover:not(:disabled) { background: #007a36; transform: translateY(-2px); }
.btn-soumettre:disabled { opacity: 0.7; cursor: not-allowed; }

/*  CIVICBOT */
.civicbot-container { display: grid; grid-template-columns: 1fr 1fr; gap: 60px; align-items: center; }

.civicbot-badge { display: inline-flex; align-items: center; gap: 8px; background: rgba(244,121,32,0.15); border: 1px solid rgba(244,121,32,0.4); color: #F47920; padding: 6px 16px; border-radius: 50px; font-size: 13px; font-weight: 600; margin-bottom: 16px; }
.civicbot-title { font-family: 'Playfair Display', serif; font-size: 30px; font-weight: 700; color: white; margin-bottom: 16px; }
.civicbot-desc { font-size: 14px; color: rgba(255,255,255,0.65); line-height: 1.7; margin-bottom: 20px; }
.civicbot-features { list-style: none; display: flex; flex-direction: column; gap: 10px; margin-bottom: 28px; }
.civicbot-features li { font-size: 14px; color: rgba(255,255,255,0.8); display: flex; align-items: center; gap: 8px; }

.btn-civicbot { padding: 14px 30px; background: #F47920; color: white; border: none; border-radius: 12px; font-size: 15px; font-weight: 600; cursor: pointer; font-family: 'DM Sans', sans-serif; transition: all 0.3s; display: inline-flex; align-items: center; gap: 8px; }
.btn-civicbot:hover { background: #e06010; transform: translateY(-2px); }

.chat-demo { background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.1); border-radius: 20px; padding: 24px; display: flex; flex-direction: column; gap: 14px; }
.chat-msg { display: flex; align-items: flex-end; gap: 10px; }
.chat-msg.user { flex-direction: row-reverse; }
.chat-bubble { background: rgba(255,255,255,0.1); border-radius: 14px; padding: 12px 16px; font-size: 13px; color: rgba(255,255,255,0.85); max-width: 80%; line-height: 1.5; }
.chat-msg.user .chat-bubble { background: #F47920; color: white; }
.chat-input-demo { display: flex; gap: 8px; margin-top: 6px; }
.chat-input-demo input { flex: 1; padding: 10px 16px; background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.15); border-radius: 50px; color: rgba(255,255,255,0.5); font-size: 13px; font-family: 'DM Sans', sans-serif; }
.chat-input-demo button { padding: 10px 18px; background: #F47920; color: white; border: none; border-radius: 50px; font-size: 13px; cursor: pointer; font-family: 'DM Sans', sans-serif; }




/*SECTION SONDAGES */

    /*  SONDAGES  */
.section-sondages {
  padding: 60px 0;
  background: #f8f9fa;
}

.sondages-list {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}

   /* CARD SONDAGE */
.sondage-card-full {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
  border: 1px solid #e8e8e8;
  transition: box-shadow 0.3s ease, transform 0.3s ease;
}

.sondage-card-full:hover {
  box-shadow: 0 6px 20px rgba(0,0,0,0.10);
  transform: translateY(-2px);
}

/*HEADER SONDAGE*/
.sondage-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
  gap: 10px;
}

.sondage-meta {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.sondage-date {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #999;
}

.sondage-auteur {
  font-size: 12px;
  color: #888;
}

.meta-icon {
  width: 14px;
  height: 14px;
  opacity: 0.6;
}

/* BADGE LOI */
.sondage-loi-badge {
  display: flex;
  align-items: center;
  gap: 6px;
  background: #f5f5f5;
  color: #666;
  padding: 4px 12px;
  border-radius: 6px;
  font-size: 11px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
}

.sondage-loi-badge:hover {
  background: #0d1b2a;
  color: #fff;
}

.voir-loi {
  font-size: 10px;
  opacity: 0.7;
}

/* QUESTION */
.sondage-question {
  font-size: 16px;
  font-weight: 600;
  color: #1a1a2e;
  line-height: 1.4;
  margin-bottom: 18px;
}

/* RÉSULTATS BARRES */
.sondage-results {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 16px;
}

.result-row {
  display: flex;
  align-items: center;
  gap: 10px;
}

.result-label-wrap {
  display: flex;
  align-items: center;
  gap: 6px;
  width: 70px;
  flex-shrink: 0;
}

.vote-icon {
  width: 14px;
  height: 14px;
  opacity: 0.7;
}

.result-label {
  font-size: 12px;
  font-weight: 600;
  color: #666;
}

.result-bar {
  flex: 1;
  height: 8px;
  background: #f0f0f0;
  border-radius: 4px;
  overflow: hidden;
}

.result-fill {
  height: 100%;
  border-radius: 4px;
  transition: width 0.6s ease;
}

.pour-fill {
  background: #1a1a2e;
}

.contre-fill {
  background: #e53e3e;
}

.result-pct {
  font-size: 12px;
  font-weight: 600;
  color: #333;
  width: 35px;
  text-align: right;
}

.result-count {
  font-size: 11px;
  color: #999;
  width: 30px;
}

/* SIMULATION  */
.simulation-toggle {
  margin-bottom: 12px;
}

.btn-simuler-toggle {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 10px 16px;
  background: #1a1a2e;
  color: #fff;
  border: none;
  border-radius: 8px;
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  font-family: 'DM Sans', sans-serif;
  transition: all 0.2s ease;
  width: 100%;
}

.btn-simuler-toggle:hover {
  background: #0d1b2a;
}

.btn-icon {
  width: 14px;
  height: 14px;
}

/* PANNEAU SIMULATION  */
.simulation-panel {
  background: #fafafa;
  border-radius: 10px;
  padding: 16px;
  margin-bottom: 14px;
  border: 1px solid #eee;
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(-6px); }
  to { opacity: 1; transform: translateY(0); }
}

.sim-form {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  margin-bottom: 12px;
  align-items: flex-end;
}

.sim-group {
  display: flex;
  flex-direction: column;
  gap: 4px;
  flex: 1;
  min-width: 140px;
}

.sim-group label {
  font-size: 10px;
  font-weight: 600;
  color: #888;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.sim-group select {
  padding: 8px 10px;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 12px;
  outline: none;
  font-family: 'DM Sans', sans-serif;
  background: #fff;
  cursor: pointer;
}

.sim-group select:focus {
  border-color: #1a1a2e;
}

.btn-lancer-sim {
  padding: 8px 16px;
  background: #1a1a2e;
  color: #fff;
  border: none;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  font-family: 'DM Sans', sans-serif;
  white-space: nowrap;
}

.btn-lancer-sim:hover:not(:disabled) {
  background: #0d1b2a;
}

.btn-lancer-sim:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* RÉSULTAT SIMULATION  */
.sim-result {
  background: #fff;
  border-radius: 8px;
  padding: 14px;
  border-left: 3px solid #1a1a2e;
  margin-top: 10px;
}

.sim-result-header {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 11px;
  font-weight: 600;
  color: #1a1a2e;
  margin-bottom: 8px;
}

.sim-result p {
  font-size: 13px;
  color: #555;
  line-height: 1.6;
}

.sim-loading {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 0;
  color: #888;
  font-size: 12px;
}

/*  VOTE SECTION */
.sondage-vote-section {
  border-top: 1px solid #f0f0f0;
  padding-top: 14px;
  margin-top: 2px;
}

.vote-buttons {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
  margin-bottom: 6px;
}

.btn-vote-pour {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 10px;
  background: #f8f9fa;
  color: #1a1a2e;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  font-family: 'DM Sans', sans-serif;
  transition: all 0.2s ease;
}

.btn-vote-pour:hover:not(:disabled), .btn-vote-pour.active {
  background: #1a1a2e;
  color: #fff;
  border-color: #1a1a2e;
}

.btn-vote-pour.active {
  box-shadow: 0 4px 10px rgba(26, 26, 46, 0.2);
  transform: translateY(-1px);
}

.btn-vote-pour:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.btn-vote-contre {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 10px;
  background: #f8f9fa;
  color: #1a1a2e;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  font-family: 'DM Sans', sans-serif;
  transition: all 0.2s ease;
}

.btn-vote-contre:hover:not(:disabled), .btn-vote-contre.active {
  background: #e53e3e;
  color: #fff;
  border-color: #e53e3e;
}

.btn-vote-contre.active {
  box-shadow: 0 4px 10px rgba(229, 62, 62, 0.2);
  transform: translateY(-1px);
}

.btn-vote-contre:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

/*  DÉJÀ VOTÉ */
.deja-vote {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 10px;
  background: #f8f9fa;
  color: #888;
  border-radius: 8px;
  font-size: 12px;
  font-weight: 500;
  border: 1px solid #eee;
}

/* MON VOTE ACTUEL */
.mon-vote-actuel {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  margin-bottom: 8px;
  padding: 6px 12px;
  border-radius: 6px;
  font-size: 11px;
  font-weight: 500;
  color: #666;
  background: #f8f9fa;
  border: 1px solid #eee;
}

/* INFO CONNEXION */
.vote-info {
  text-align: center;
  font-size: 11px;
  color: #bbb;
  margin-top: 6px;
}

/* LOADING / EMPTY */
.loading-state {
  display: flex;
  justify-content: center;
  padding: 50px;
}

.spinner-large {
  width: 36px;
  height: 36px;
  border: 3px solid #f0f0f0;
  border-top-color: #1a1a2e;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.empty-state {
  text-align: center;
  padding: 40px;
  color: #bbb;
  font-size: 14px;
  background: #fff;
  border-radius: 12px;
  border: 1px solid #eee;
}


/* INFO CONNEXION  */
.vote-info {
  text-align: center;
  font-size: 13px;
  color: #aaa;
  margin-top: 8px;
  font-style: italic;
}

/* LOADING / EMPTY */
.loading-state {
  display: flex;
  justify-content: center;
  padding: 60px;
}

.spinner-large {
  width: 44px;
  height: 44px;
  border: 4px solid #f0f0f0;
  border-top-color: #F47920;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.empty-state {
  text-align: center;
  padding: 50px;
  color: #bbb;
  font-size: 15px;
  background: white;
  border-radius: 16px;
  border: 2px dashed #e0e0e0;
}


.legis-actions{
  display:flex;
  gap:10px;
  margin-top: 10px;
  flex-wrap: wrap;
}

.btn-commenter-loi{
  padding: 9px 12px;
  background: #f8f9fa;
  color: #555;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 12px;
  cursor: pointer;
  display:flex;
  align-items:center;
  gap:6px;
  font-family: 'DM Sans', sans-serif;
  transition: all 0.3s;
}

.btn-commenter-loi:hover{
  background:#E8F5E9;
  color:#009A44;
}

/* HOWTO */
.howto-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 30px; margin-top: 40px; }

.howto-step { text-align: center; padding: 30px 20px; background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.1); border-radius: 20px; transition: all 0.3s; }
.howto-step:hover { background: rgba(244,121,32,0.1); border-color: rgba(244,121,32,0.3); }
.step-number { font-family: 'Playfair Display', serif; font-size: 48px; font-weight: 800; color: rgba(244,121,32,0.3); line-height: 1; margin-bottom: 10px; }
.howto-step h3 { font-size: 18px; font-weight: 700; color: white; margin-bottom: 10px; }
.howto-step p { font-size: 13px; color: rgba(255,255,255,0.6); line-height: 1.6; }

/* FOOTER  */
.footer { background: #0a1628; padding: 60px 0 0; }
.footer-container { display: grid; grid-template-columns: 2fr 1fr 1fr 1fr; gap: 40px; padding-bottom: 40px; border-bottom: 1px solid rgba(255,255,255,0.08); }
.footer-logo { font-family: 'Playfair Display', serif; font-size: 24px; font-weight: 800; margin-bottom: 12px; }
.footer-desc { font-size: 13px; color: rgba(255,255,255,0.5); line-height: 1.7; margin-bottom: 16px; }
.footer-flag { display: flex; gap: 2px; }
.ff-o { width: 24px; height: 4px; background: #F47920; border-radius: 2px; }
.ff-w { width: 24px; height: 4px; background: rgba(255,255,255,0.5); border-radius: 2px; }
.ff-g { width: 24px; height: 4px; background: #009A44; border-radius: 2px; }
.footer-col h4 { font-size: 13px; font-weight: 700; color: rgba(255,255,255,0.8); margin-bottom: 16px; text-transform: uppercase; letter-spacing: 1px; }
.footer-col ul { list-style: none; display: flex; flex-direction: column; gap: 10px; }
.footer-col ul li a { font-size: 13px; color: rgba(255,255,255,0.5); text-decoration: none; transition: color 0.3s; }
.footer-col ul li a:hover { color: #F47920; }
.footer-col ul li { font-size: 13px; color: rgba(255,255,255,0.5); display: flex; align-items: center; gap: 6px; }
.footer-bottom { padding: 20px 24px; text-align: center; font-size: 12px; color: rgba(255,255,255,0.3); }

/*  MODAL */
.modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.6); display: flex; align-items: center; justify-content: center; z-index: 1000; backdrop-filter: blur(4px); }
.modal-box { background: white; border-radius: 20px; padding: 40px; text-align: center; max-width: 380px; width: 90%; box-shadow: 0 30px 60px rgba(0,0,0,0.3); }
.modal-box h3 { font-size: 22px; font-weight: 700; color: #1A1A2E; margin-bottom: 10px; }
.modal-box p { font-size: 14px; color: #888; margin-bottom: 24px; }
.modal-buttons { display: flex; gap: 12px; justify-content: center; }
.btn-modal-login { padding: 11px 28px; background: #F47920; color: white; border-radius: 50px; text-decoration: none; font-size: 14px; font-weight: 600; }
.btn-modal-cancel { padding: 11px 28px; background: #f5f5f5; color: #555; border: none; border-radius: 50px; font-size: 14px; font-weight: 600; cursor: pointer; font-family: 'DM Sans', sans-serif; }

/* MESSAGES */
.success-msg { color: #009A44; font-size: 13px; padding: 10px 14px; background: #f0fff4; border-radius: 8px; border-left: 3px solid #009A44; }
.error-msg { color: #e53e3e; font-size: 13px; padding: 10px 14px; background: #fff5f5; border-radius: 8px; border-left: 3px solid #e53e3e; }

/*  LOADING  */
.loading-state { text-align: center; padding: 40px; color: #aaa; }
.spinner-large { width: 40px; height: 40px; border: 3px solid #eee; border-top-color: #F47920; border-radius: 50%; animation: spin 0.8s linear infinite; margin: 0 auto 16px; }
@keyframes spin { to { transform: rotate(360deg); } }
.empty-state { text-align: center; padding: 40px; color: #aaa; font-size: 14px; display: flex; flex-direction: column; align-items: center; gap: 10px; }

.btn-mon-compte {
  padding: 8px 16px;
  background: #009A44;
  color: white;
  border-radius: 50px;
  font-size: 13px;
  font-weight: 600;
  text-decoration: none;
  transition: all 0.3s;
}
.btn-mon-compte:hover {
  background: #007a36;
}
/*  RESPONSIVE  */
@media (max-width: 768px) {
  .nav-menu { display: none; }
  .hero-title { font-size: 36px; }
  .lois-grid { grid-template-columns: 1fr; }
  .legislation-grid { grid-template-columns: 1fr; }
  .sondages-grid { grid-template-columns: 1fr; }
  .civicbot-container { grid-template-columns: 1fr; }
  .howto-grid { grid-template-columns: 1fr; }
  .footer-container { grid-template-columns: 1fr 1fr; }
  .preoc-container { grid-template-columns: 1fr; }
}

@media (max-width: 900px) {
  .sondages-list {
    grid-template-columns: 1fr;
  }
}


/* RESPONSIVE  petitions*/
@media (max-width: 768px) {
  .petitions-grid {
    grid-template-columns: 1fr;
  }
}
</style>