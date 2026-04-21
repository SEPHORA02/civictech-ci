<template>
  <div class="dashboard">

    <!-- ═══════════ SIDEBAR ═══════════ -->
    <aside class="sidebar">

      <!-- Logo -->
      <div class="sidebar-logo">
        <span class="logo-civic">Civic</span><span class="logo-tech">Tech CI</span>
      </div>

      <!-- Menu -->
      <nav class="sidebar-nav">
        <button
          v-for="item in menuItems"
          :key="item.key"
          :class="['nav-item', { active: activeSection === item.key }]"
          @click="activeSection = item.key"
        >
          <span class="nav-icon"> <img :src="item.icon" width="20" /></span>
          <span class="nav-label">{{ item.label }}</span>
          <span v-if="item.badge" class="nav-badge">{{ item.badge }}</span>
        </button>
      </nav>

      <!-- Utilisateur -->
      <div class="sidebar-user">
        <div class="user-avatar">{{ username?.charAt(0)?.toUpperCase() }}</div>
        <div class="user-info">
          <p class="user-name">{{ username }}</p>
          <p class="user-role">Parlementaire</p>
        </div>
        <button @click="seDeconnecter" class="btn-logout" title="Déconnexion">⏻</button>
      </div>

    </aside>

    <!-- ═══════════ CONTENU PRINCIPAL ═══════════ -->
    <main class="main-content">

      <!-- Header -->
      <div class="content-header">
        <div>
          <h1 class="page-title">{{ menuItems.find(m => m.key === activeSection)?.title }}</h1>
          <p class="page-subtitle">{{ menuItems.find(m => m.key === activeSection)?.subtitle }}</p>
        </div>
        <button @click="chargerDonnees" class="btn-refresh">
          🔄 Actualiser
        </button>
      </div>

      <!-- Loading global -->
      <div v-if="loading" class="loading-overlay">
        <div class="spinner"></div>
        <p>Chargement...</p>
      </div>

      <!-- ══ SECTION : TABLEAU DE BORD ══ -->
      <div v-if="activeSection === 'dashboard'" class="section-content">

        <div class="stats-grid">
          <div class="stat-card orange">
            <div class="stat-info">
              <p class="stat-label">Total Lois</p>
              <p class="stat-value">{{ stats.total_lois || 0 }}</p>
              <p class="stat-sub">Projets publiés</p>
            </div>
          </div>
          <div class="stat-card green">
            <div class="stat-info">
              <p class="stat-label">Citoyens inscrits</p>
              <p class="stat-value">{{ stats.total_citoyens || 0 }}</p>
              <p class="stat-sub">Utilisateurs actifs</p>
            </div>
          </div>
          <div class="stat-card blue">
            <div class="stat-info">
              <p class="stat-label">Commentaires</p>
              <p class="stat-value">{{ stats.total_commentaires || 0 }}</p>
              <p class="stat-sub">Avis citoyens</p>
            </div>
          </div>
          <div class="stat-card purple">
            <div class="stat-info">
              <p class="stat-label">Pétitions</p>
              <p class="stat-value">{{ stats.total_petitions || 0 }}</p>
              <p class="stat-sub">{{ stats.total_signatures || 0 }} signatures</p>
            </div>
          </div>
        </div>

        <div class="dashboard-grid">
          <div class="card">
            <h3 class="card-title">Lois par statut</h3>
            <div class="statut-list">
              <div v-for="(count, statut) in stats.lois_par_statut" :key="statut" class="statut-item">
                <div class="statut-left">
                  <span :class="['statut-dot', `dot-${statut}`]"></span>
                  <span class="statut-name">{{ statutLabel(statut) }}</span>
                </div>
                <div class="statut-right">
                  <div class="statut-bar-wrap">
                    <div class="statut-bar-fill" :style="{ width: getBarWidth(count, stats.total_lois) + '%', background: statutColor(statut) }"></div>
                  </div>
                  <span class="statut-count">{{ count }}</span>
                </div>
              </div>
            </div>
          </div>

          <div class="card">
            <h3 class="card-title">Lois par catégorie</h3>
            <div class="statut-list">
              <div v-for="(count, cat) in stats.lois_par_categorie" :key="cat" class="statut-item">
                <div class="statut-left" style="width: 180px;">
                  <span class="statut-name">{{ categorieLabel(cat) }}</span>
                </div>
                <div class="statut-right">
                  <div class="statut-bar-wrap">
                    <div class="statut-bar-fill" :style="{ width: getBarWidth(count, stats.total_lois) + '%', background: '#009A44' }"></div>
                  </div>
                  <span class="statut-count">{{ count }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>

      </div>

      <!-- ══ SECTION : GESTION DES LOIS ══ -->
      <div v-if="activeSection === 'lois'" class="section-content">

        <div class="actions-bar">
          <input v-model="searchLoi" type="text" placeholder="Rechercher une loi..." class="search-input" />
          <select v-model="filtreStatut" class="filter-select">
            <option value="">Tous les statuts</option>
            <option value="en_discussion">En discussion</option>
            <option value="depot">Dépôt</option>
            <option value="commission">Commission</option>
            <option value="vote">Vote</option>
            <option value="adopte">Adopté</option>
            <option value="rejete">Rejeté</option>
          </select>
          <button @click="showModalCreerLoi = true" class="btn-creer">Nouvelle Loi</button>
        </div>

        <div class="card">
          <table class="data-table">
            <thead>
              <tr>
                <th>#</th>
                <th>Titre</th>
                <th>Catégorie</th>
                <th>Statut</th>
                <th>Score</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="loi in loisFiltrees" :key="loi.id">
                <td class="td-id">{{ loi.id }}</td>
                <td class="td-titre">{{ loi.titre }}</td>
                <td><span class="tag-categorie">{{ categorieLabel(loi.categorie) }}</span></td>
                <td>
                  <span :class="['tag-statut', `statut-${loi.statut}`]">{{ statutLabel(loi.statut) }}</span>
                </td>
                <td class="td-score">⭐ {{ loi.score || 0 }}</td>
                <td>
                  <div class="action-btns">
                    <button @click="modifierStatut(loi)" class="btn-action edit">Modifier</button>
                    <button @click="analyserLoi(loi.id)" class="btn-action analyse">Analyser</button>
                    <button @click="resumerLoi(loi.id)" class="btn-action resume">Résumé</button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
          <div v-if="loisFiltrees.length === 0" class="empty-table">Aucune loi trouvée</div>
        </div>

      </div>

      <!-- ══ SECTION : ANALYSE CITOYENNE ══ -->
      <div v-if="activeSection === 'analyse'" class="section-content">

        <div class="card mt-20">
          <h3 class="card-title">🤖 Analyse IA des commentaires</h3>
          <div class="ia-section">
            <select v-model="loiSelectionneeIA" class="filter-select" style="max-width: 400px;">
              <option value="">Choisir une loi à analyser</option>
              <option v-for="loi in lois" :key="loi.id" :value="loi.id">{{ loi.titre }}</option>
            </select>
            <button @click="lancerAnalyseIA" class="btn-creer" :disabled="!loiSelectionneeIA || loadingIA">
              {{ loadingIA ? ' Analyse...' : 'Analyser avec IA' }}
            </button>
          </div>
          <div v-if="analyseIA" class="ia-result">
            <h4>Résultat de l'analyse :</h4>
            <p>{{ analyseIA }}</p>
          </div>
        </div>

        <div class="card mt-20">
          <h3 class="card-title">Préoccupations citoyennes par localité</h3>

          <div class="localite-filtres">
            <select v-model="localiteSelectionnee" class="filter-select" style="max-width: 280px;">
              <option value="">Toutes les localités</option>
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

            <select v-model="categoriePreoccupation" class="filter-select" style="max-width: 220px;">
              <option value="">Toutes catégories</option>
              <option value="institutions">Institutions & Vie Politique</option>
              <option value="economie">Économie & Finances</option>
              <option value="social">Affaires Sociales & Famille</option>
              <option value="sante">Santé Publique</option>
              <option value="education">Éducation & Culture</option>
              <option value="justice">Justice & Sécurité</option>
              <option value="environnement">Environnement & Énergie</option>
              <option value="travail">Travail & Emploi</option>
              <option value="transports">Transports & Infra</option>
              <option value="diplomatie">Affaires Étrangères</option>
              <option value="autre">Autre</option>
            </select>

            <button @click="filtrerPreoccupations" class="btn-creer" :disabled="loadingPreoccupations">
              {{ loadingPreoccupations ? 'Chargement...' : ' Filtrer' }}
            </button>

            <button @click="reinitialiserFiltres" class="btn-reinit">🔄 Réinitialiser</button>
          </div>

          <div v-if="statsLocalites.length > 0" class="localite-stats-grid">
            <div
              v-for="stat in statsLocalites"
              :key="stat.localite"
              class="localite-stat-card"
              :class="{ active: localiteSelectionnee === stat.localite }"
              @click="selectionnerLocalite(stat.localite)"
            >
              <div class="localite-stat-info">
                <span class="localite-nom">{{ stat.localite }}</span>
                <span class="localite-count">{{ stat.count }} préoccupation{{ stat.count > 1 ? 's' : '' }}</span>
              </div>
            </div>
          </div>

          <div v-else-if="!loadingPreoccupations && preoccupations.length === 0" class="empty-state">
            <p>Aucune préoccupation enregistrée pour le moment.</p>
          </div>

          <div v-if="loadingPreoccupations" class="loading-state">
            <div class="spinner"></div>
            <span>Chargement des préoccupations...</span>
          </div>

          <div v-else-if="preoccupationsFiltrees.length > 0" class="preoccupations-liste">
            <div v-for="preoc in preoccupationsFiltrees" :key="preoc.id" class="preoccupation-item">
              <div class="preoc-header">
                <div class="preoc-left">
                  <span class="preoc-badge-localite">{{ preoc.localite }}</span>
                  <span class="preoc-badge-categorie">{{ preoc.categorie }}</span>
                </div>
                <span class="preoc-date">{{ formaterDate(preoc.date_creation) }}</span>
              </div>
              <h4 class="preoc-titre">{{ preoc.titre }}</h4>
              <p class="preoc-description">{{ preoc.description }}</p>
              <div class="preoc-footer">
                <span class="preoc-citoyen">{{ preoc.citoyen_nom || 'Citoyen anonyme' }}</span>
              </div>
            </div>
          </div>

          <div v-else-if="!loadingPreoccupations && preoccupations.length > 0" class="empty-state">
            <p>Aucune préoccupation trouvée pour ces critères.</p>
          </div>

        </div>

      </div>

      <!-- ══ SECTION : STATISTIQUES ══ -->
      <div v-if="activeSection === 'statistiques'" class="section-content">


        <div class="card mt-20">
          <h3 class="card-title">Pétitions et signatures</h3>
          <table class="data-table">
            <thead>
              <tr>
                <th>Titre</th>
                <th>Loi concernée</th>
                <th>Créateur</th>
                <th>Signatures</th>
                <th>Date</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="p in detailStats.details_petitions" :key="p.id">
                <td class="td-titre">{{ p.titre }}</td>
                <td>{{ p.loi }}</td>
                <td>{{ p.createur }}</td>
                <td><span class="score-badge">{{ p.nb_signatures }}</span></td>
                <td class="td-date">{{ formatDate(p.date) }}</td>
              </tr>
            </tbody>
          </table>
        </div>

      </div>

      <!-- ══ SECTION : EXPORT PDF ══ -->
      <div v-if="activeSection === 'export'" class="section-content">
        <div class="card">
          <h3 class="card-title">Exporter le rapport officiel</h3>
          <p class="card-desc">Générez un rapport PDF complet avec toutes les statistiques et analyses.</p>
          <div class="export-preview">
            <div class="preview-info">
              <h4>Rapport CivicTech CI</h4>
              <p>Contient : statistiques globales, préoccupations citoyennes, zone de signature officielle</p>
              <ul>
                <li>- Statistiques globales</li>
                <li>- Préoccupations par localité</li>
                <li>- Lois par statut et catégorie</li>
                <li>- Zone de signature parlementaire</li>
              </ul>
            </div>
          </div>
          <button @click="exporterPDF" class="btn-export" :disabled="loadingPDF">
            {{ loadingPDF ? ' Génération...' : 'Télécharger le rapport PDF' }}
          </button>
          <p v-if="exportSuccess" class="export-success">✅ Rapport généré avec succès !</p>
        </div>
      </div>

      <!-- ══ SECTION : ACTUALITÉS LÉGISLATIVES ══ -->
      <div v-if="activeSection === 'actualites'" class="section-content">
        <div class="sondage-actions-bar">
          <div>
            <h2 class="sondage-section-title">Mes Actualités</h2>
          </div>
          <button @click="showModalActu = true" class="btn-creer">
            + Publier une actualité
          </button>
        </div>

        <div v-if="loadingActus" class="loading-state">
          <div class="spinner"></div>
          <span>Chargement...</span>
        </div>

        <div v-else-if="actualitesLegislatives.length === 0" class="empty-state mt-20">
          <p>Aucune actualité publiée pour le moment.</p>
        </div>

        <div v-else class="sondages-parl-grid">
          <div v-for="actu in actualitesLegislatives" :key="actu.id" class="sondage-parl-card">
            
            <div class="sondage-parl-header">
              <div>
                <p class="sondage-parl-date">{{ formatDate(actu.date_creation) }}</p>
                <span v-if="actu.loi_titre" class="sondage-parl-loi">{{ actu.loi_titre }}</span>
              </div>
              <div class="sondage-total-badge" style="background:#009A44">
                {{ actu.nb_commentaires || 0 }} comm.
              </div>
            </div>

            <h3 class="sondage-parl-question">{{ actu.titre }}</h3>
            <p style="font-size:13px;color:#555;margin-bottom:12px;">{{ actu.description }}</p>

            <button
              @click="analyserActualite(actu)"
              class="btn-synthese-ia"
              :disabled="loadingAnalyseActu === actu.id"
              style="background:#F47920;color:white;"
            >
              <span v-if="loadingAnalyseActu === actu.id">⏳ Analyse en cours...</span>
              <span v-else>🤖 Synthèse IA des commentaires</span>
            </button>

            <div v-if="syntheseActusResultats[actu.id]" class="synthese-result">
              <div class="synthese-header">
                <span class="synthese-icon">🤖</span>
                <span class="synthese-title">Analyse IA — Actualité</span>
              </div>
              <p class="synthese-text" style="white-space:pre-line;">{{ syntheseActusResultats[actu.id] }}</p>
            </div>
          </div>
        </div>
      </div>

      <!-- ══ SECTION : SONDAGES ══ -->
      <div v-if="activeSection === 'sondages'" class="section-content">

        <!-- Bouton créer sondage -->
        <div class="sondage-actions-bar">
          <div>
            <h2 class="sondage-section-title">Mes sondages</h2>
          </div>
          <button @click="showModalSondage = true" class="btn-creer">
            + Créer un sondage
          </button>
        </div>

        <!-- Liste des sondages -->
        <div v-if="loadingSondagesParl" class="loading-state">
          <div class="spinner"></div>
          <span>Chargement...</span>
        </div>

        <div v-else-if="sondagesParl.length === 0" class="empty-state mt-20">
          <p>Aucun sondage créé pour le moment.</p>
          <p style="font-size: 12px; margin-top: 8px;">Cliquez sur "Créer un sondage" pour commencer.</p>
        </div>

        <div v-else class="sondages-parl-grid">
          <div v-for="sondage in sondagesParl" :key="sondage.id" class="sondage-parl-card">

            <!-- Header -->
            <div class="sondage-parl-header">
              <div>
                <p class="sondage-parl-date">{{ formatDate(sondage.date_creation) }}</p>
                <span v-if="sondage.loi_titre" class="sondage-parl-loi">{{ sondage.loi_titre }}</span>
              </div>
              <div class="sondage-total-badge">
                {{ (sondage.pour || 0) + (sondage.contre || 0) }} votes
              </div>
            </div>

            <!-- Question -->
            <h3 class="sondage-parl-question">{{ sondage.question }}</h3>

            <!-- Barres résultats -->
            <div class="sondage-parl-results">
              <!-- POUR -->
              <div class="sondage-parl-row">
                <span class="sondage-parl-label pour-label">Pour</span>
                <div class="sondage-parl-bar-wrap">
                  <div
                    class="sondage-parl-fill pour-fill"
                    :style="{ width: getPourcentagePour(sondage) + '%' }"
                  ></div>
                </div>
                <span class="sondage-parl-pct">{{ getPourcentagePour(sondage) }}%</span>
                <span class="sondage-parl-nb">({{ sondage.pour || 0 }})</span>
              </div>

              <!-- CONTRE -->
              <div class="sondage-parl-row">
                <span class="sondage-parl-label contre-label">Contre</span>
                <div class="sondage-parl-bar-wrap">
                  <div
                    class="sondage-parl-fill contre-fill"
                    :style="{ width: getPourcentageContre(sondage) + '%' }"
                  ></div>
                </div>
                <span class="sondage-parl-pct">{{ getPourcentageContre(sondage) }}%</span>
                <span class="sondage-parl-nb">({{ sondage.contre || 0 }})</span>
              </div>
            </div>

            <!-- Bouton synthèse IA -->
            <button
              @click="lancerSyntheseIA(sondage)"
              class="btn-synthese-ia"
              :disabled="loadingSynthese === sondage.id"
            >
              <span v-if="loadingSynthese === sondage.id">Analyse en cours...</span>
              <span v-else>🤖 Synthèse IA</span>
            </button>

            <!-- Résultat synthèse -->
            <div v-if="syntheseResultats[sondage.id]" class="synthese-result">
              <div class="synthese-header">
                <span class="synthese-icon">🤖</span>
                <span class="synthese-title">Analyse IA — Synthèse du sondage</span>
              </div>
              <p class="synthese-text">{{ syntheseResultats[sondage.id] }}</p>
            </div>

          </div>
        </div>

      </div>

    </main>

    <!-- ═══════════ MODAL CRÉER LOI ═══════════ -->
    <div v-if="showModalCreerLoi" class="modal-overlay" @click="showModalCreerLoi = false">
      <div class="modal-box large" @click.stop>
        <h3 class="modal-title">Créer un nouveau projet de loi</h3>

        <div class="form-group">
          <label>Titre *</label>
          <input v-model="nouvelleLoi.titre" type="text" placeholder="Titre du projet de loi" class="modal-input" />
        </div>

        <div class="form-group">
          <label>Description *</label>
          <textarea v-model="nouvelleLoi.description" placeholder="Description courte" class="modal-textarea" rows="3"></textarea>
        </div>

        <div class="form-group">
          <label>Contenu complet *</label>
          <textarea v-model="nouvelleLoi.contenu" placeholder="Contenu complet de la loi (articles...)" class="modal-textarea" rows="5"></textarea>
        </div>

        <div class="form-row">
          <div class="form-group">
            <label>Catégorie</label>
            <select v-model="nouvelleLoi.categorie" class="modal-input">
              <option value="education">Éducation</option>
              <option value="sante">Santé</option>
              <option value="economie">Économie</option>
              <option value="securite">Sécurité</option>
              <option value="social">Social</option>
              <option value="environnement">Environnement</option>
              <option value="technologies">Technologies</option>
              <option value="autre">Autre</option>
            </select>
          </div>
          <div class="form-group">
            <label>Statut initial</label>
            <select v-model="nouvelleLoi.statut" class="modal-input">
              <option value="en_discussion">En discussion</option>
              <option value="depot">Dépôt</option>
              <option value="commission">Commission</option>
              <option value="promulgue">Promulgué</option>
            </select>
          </div>
        </div>

        <div class="form-group">
          <label>Fichier PDF (Optionnel)</label>
          <input type="file" @change="onFileChange" accept="application/pdf" class="modal-input" />
        </div>

        <p v-if="errorLoi" class="error-msg">{{ errorLoi }}</p>
        <p v-if="successLoi" class="success-msg">{{ successLoi }}</p>

        <div class="modal-actions">
          <button @click="creerLoi" class="btn-creer" :disabled="loadingCreer">
            {{ loadingCreer ? ' Création...' : ' Créer la loi' }}
          </button>
          <button @click="showModalCreerLoi = false" class="btn-cancel">Annuler</button>
        </div>
      </div>
    </div>

    <!-- ══ MODAL CRÉER SONDAGE ══ -->
    <div v-if="showModalSondage" class="modal-overlay" @click="showModalSondage = false">
      <div class="modal-box" @click.stop>
        <h3 class="modal-title">Créer un sondage</h3>

        <div class="form-group">
          <label>Question *</label>
          <input
            v-model="nouveauSondage.question"
            type="text"
            placeholder="Ex: Êtes-vous favorable à cette loi ?"
            class="modal-input"
          />
        </div>

        <div class="form-group">
          <label>Loi associée *</label>
          <select v-model="nouveauSondage.projet" class="modal-input">
            <option value="">Choisir une loi...</option>
            <option v-for="loi in lois" :key="loi.id" :value="loi.id">{{ loi.titre }}</option>
          </select>
        </div>

        <p v-if="errorSondage" class="error-msg">{{ errorSondage }}</p>
        <p v-if="successSondage" class="success-msg"> {{ successSondage }}</p>

        <div class="modal-actions">
          <button @click="creerSondage" class="btn-creer" :disabled="loadingSondage">
            {{ loadingSondage ? 'Création...' : ' Créer le sondage' }}
          </button>
          <button @click="showModalSondage = false" class="btn-cancel">Annuler</button>
        </div>
      </div>
    </div>

    <!-- ══ MODAL CRÉER ACTUALITÉ ══ -->
    <div v-if="showModalActu" class="modal-overlay" @click="showModalActu = false">
      <div class="modal-box" @click.stop>
        <h3 class="modal-title">Publier une Actualité Législative</h3>

        <div class="form-group">
          <label>Titre *</label>
          <input
            v-model="nouvelleActu.titre"
            type="text"
            placeholder="Ex: Assemblée Nationale - Séance plénière du..."
            class="modal-input"
          />
        </div>
        
        <div class="form-group">
          <label>Description *</label>
          <textarea
            v-model="nouvelleActu.description"
            placeholder="Détails de l'actualité, de l'événement..."
            class="modal-textarea"
            rows="4"
          ></textarea>
        </div>

        <div class="form-group">
          <label>Lier à un projet de loi (Optionnel)</label>
          <select v-model="nouvelleActu.projet" class="modal-input">
            <option value="">Aucune loi</option>
            <option v-for="loi in lois" :key="loi.id" :value="loi.id">{{ loi.titre }}</option>
          </select>
        </div>

        <p v-if="actuError" class="error-msg">{{ actuError }}</p>
        <p v-if="actuSuccess" class="success-msg"> {{ actuSuccess }}</p>

        <div class="modal-actions">
          <button @click="creerActualite" class="btn-creer" :disabled="loadingCreerActu">
            {{ loadingCreerActu ? ' Publication...' : ' Publier' }}
          </button>
          <button @click="showModalActu = false" class="btn-cancel">Annuler</button>
        </div>
      </div>
    </div>

    <!-- Modal modifier statut -->
    <div v-if="showModalStatut" class="modal-overlay" @click="showModalStatut = false">
      <div class="modal-box" @click.stop>
        <h3 class="modal-title">Modifier le statut</h3>
        <p class="modal-subtitle">{{ loiSelectionnee?.titre }}</p>

        <div class="form-group">
          <label>Nouveau statut</label>
          <select v-model="nouveauStatut" class="modal-input">
            <option value="en_discussion">En discussion</option>
            <option value="depot">Dépôt</option>
            <option value="commission">En Commission</option>
            <option value="vote">En Vote</option>
            <option value="adopte">Adopté ✅</option>
            <option value="rejete">Rejeté ❌</option>
          </select>
        </div>

        <div class="modal-actions">
          <button @click="sauvegarderStatut" class="btn-creer">✅ Sauvegarder</button>
          <button @click="showModalStatut = false" class="btn-cancel">Annuler</button>
        </div>
      </div>
    </div>

    <!-- Modal résumé IA -->
    <div v-if="showModalResume" class="modal-overlay" @click="showModalResume = false">
      <div class="modal-box large" @click.stop>
        <h3 class="modal-title">🤖 Résumé IA</h3>
        <div v-if="loadingResume" class="loading-ia">
          <div class="spinner"></div>
          <p>Génération du résumé en cours...</p>
        </div>
        <div v-else class="resume-content">
          <p>{{ resumeIA }}</p>
        </div>
        <button @click="showModalResume = false" class="btn-cancel mt-20">Fermer</button>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import api from '../services/api'

const router = useRouter()
const authStore = useAuthStore()
const username = computed(() => authStore.username)

const activeSection = ref('dashboard')
const loading = ref(false)
const loadingIA = ref(false)
const loadingPDF = ref(false)
const loadingCreer = ref(false)
const loadingResume = ref(false)
const exportSuccess = ref(false)

const stats = ref({})
const detailStats = ref({})
const lois = ref([])
const topLois = ref([])
const notifications = ref([])
const analyseIA = ref('')
const resumeIA = ref('')

const searchLoi = ref('')
const filtreStatut = ref('')
const loiSelectionneeIA = ref('')
const loiSelectionnee = ref(null)
const nouveauStatut = ref('')

const showModalCreerLoi = ref(false)
const showModalStatut = ref(false)
const showModalResume = ref(false)

const errorLoi = ref('')
const successLoi = ref('')

// ══ Sondages parlementaire ══
const showModalSondage = ref(false)
const loadingSondage = ref(false)
const errorSondage = ref('')
const successSondage = ref('')
const nouveauSondage = ref({ question: '', projet: '' })
const sondagesParl = ref([])
const loadingSondagesParl = ref(false)
const loadingSynthese = ref(null)
const syntheseResultats = ref({})

// ══ Préoccupations ══
const localiteSelectionnee = ref('')
const categoriePreoccupation = ref('')
const preoccupations = ref([])
const preoccupationsFiltrees = ref([])
const statsLocalites = ref([])
const loadingPreoccupations = ref(false)

const nouvelleLoi = ref({
  titre: '', description: '', contenu: '',
  categorie: 'education', statut: 'en_discussion',
  pdf_file: null
})

function onFileChange(e) {
  const file = e.target.files[0]
  if (file) {
    nouvelleLoi.value.pdf_file = file
  }
}

const menuItems = [
  { key: 'dashboard', label: 'Tableau de bord', title: 'Tableau de bord', subtitle: "Vue d'ensemble de votre activité législative" },
  { key: 'lois', label: 'Gestion des lois', title: 'Gestion des Lois', subtitle: 'Créez et gérez vos projets de loi' },
  { key: 'actualites', label: 'Actualités', title: 'Actualités Législatives', subtitle: 'Informez et interagissez avec les citoyens' },
  { key: 'analyse', label: 'Analyse citoyenne', title: 'Analyse Citoyenne', subtitle: 'Analysez les avis et commentaires des citoyens' },
  { key: 'statistiques', label: 'Statistiques', title: 'Statistiques détaillées', subtitle: 'Visualisez les données de participation' },
  { key: 'export', label: 'Export PDF', title: 'Export PDF', subtitle: 'Générez vos rapports officiels' },
  { key: 'sondages', label: 'Sondages', title: 'Sondages', subtitle: 'Créez et analysez vos sondages citoyens' },
]
const loisFiltrees = computed(() => {
  let result = lois.value
  if (filtreStatut.value) result = result.filter(l => l.statut === filtreStatut.value)
  if (searchLoi.value) result = result.filter(l => l.titre.toLowerCase().includes(searchLoi.value.toLowerCase()))
  return result
})

watch(activeSection, (val) => {
  if (val === 'analyse') chargerPreoccupations()
  if (val === 'sondages') chargerSondagesParl()
  if (val === 'actualites') chargerActualites()
})

const actualitesLegislatives = ref([])
const loadingActus = ref(false)
const showModalActu = ref(false)
const nouvelleActu = ref({ titre: '', description: '', projet: '' })
const loadingCreerActu = ref(false)
const actuSuccess = ref('')
const actuError = ref('')
const syntheseActusResultats = ref({})
const loadingAnalyseActu = ref(null)

async function chargerActualites() {
  loadingActus.value = true
  try {
    const res = await api.get('/actualites/')
    actualitesLegislatives.value = res.data
  } catch (err) {
    console.error(err)
  } finally {
    loadingActus.value = false
  }
}

async function creerActualite() {
  actuError.value = ''
  actuSuccess.value = ''
  if (!nouvelleActu.value.titre || !nouvelleActu.value.description) {
    actuError.value = 'Titre et description obligatoires.'
    return
  }
  loadingCreerActu.value = true
  try {
    await api.post('/actualites/', nouvelleActu.value)
    actuSuccess.value = 'Actualité publiée avec succès !'
    nouvelleActu.value = { titre: '', description: '', projet: '' }
    await chargerActualites()
    setTimeout(() => {
      showModalActu.value = false
      actuSuccess.value = ''
    }, 2000)
  } catch (err) {
    actuError.value = 'Erreur lors de la création.'
  } finally {
    loadingCreerActu.value = false
  }
}

async function analyserActualite(actu) {
  loadingAnalyseActu.value = actu.id
  try {
    const res = await api.get(`/gemini/analyser-actualite/${actu.id}/`)
    syntheseActusResultats.value[actu.id] = res.data.analyse || res.data.message
  } catch (err) {
    syntheseActusResultats.value[actu.id] = 'Erreur !'
  } finally {
    loadingAnalyseActu.value = null
  }
}

async function chargerDonnees() {
  loading.value = true
  try {
    const [dashRes, detailRes, loisRes, notifsRes] = await Promise.all([
      api.get('/dashboard/parlementaire/'),
      api.get('/dashboard/details/'),
      api.get('/lois/'),
      api.get('/notifications/'),
    ])
    stats.value = dashRes.data.statistiques_globales || {}
    stats.value.lois_par_statut = dashRes.data.lois_par_statut || {}
    stats.value.lois_par_categorie = dashRes.data.lois_par_categorie || {}
    topLois.value = dashRes.data.top_lois_populaires || []
    detailStats.value = detailRes.data
    lois.value = loisRes.data
    notifications.value = notifsRes.data
  } catch (_error) {
    console.error('Erreur:', _error)
  } finally {
    loading.value = false
  }
}

// ══ Sondages ══
async function chargerSondagesParl() {
  loadingSondagesParl.value = true
  try {
    const res = await api.get('/sondages/')
    sondagesParl.value = res.data
  } catch (error) {
    console.error('Erreur sondages:', error)
  } finally {
    loadingSondagesParl.value = false
  }
}

async function creerSondage() {
  errorSondage.value = ''
  successSondage.value = ''
  if (!nouveauSondage.value.question) {
    errorSondage.value = 'La question est obligatoire.'
    return
  }
  if (!nouveauSondage.value.projet) {
    errorSondage.value = 'Veuillez associer une loi.'
    return
  }
  loadingSondage.value = true
  try {
    await api.post('/sondages/', nouveauSondage.value)
    successSondage.value = 'Sondage créé avec succès !'
    nouveauSondage.value = { question: '', projet: '' }
    await chargerSondagesParl()
    setTimeout(() => {
      showModalSondage.value = false
      successSondage.value = ''
    }, 2000)
  } catch (error) {
    errorSondage.value = error.response?.data?.error || 'Erreur lors de la création.'
  } finally {
    loadingSondage.value = false
  }
}

async function lancerSyntheseIA(sondage) {
  loadingSynthese.value = sondage.id
  try {
    const res = await api.post(`/gemini/sondage/${sondage.id}/`)
    syntheseResultats.value[sondage.id] = res.data.synthese
  } catch (error) {
    syntheseResultats.value[sondage.id] = 'Service temporairement indisponible. Veuillez réessayer.'
    console.error('Erreur synthèse:', error)
  } finally {
    loadingSynthese.value = null
  }
}

function getPourcentagePour(sondage) {
  const total = (sondage.pour || 0) + (sondage.contre || 0)
  return total === 0 ? 0 : Math.round((sondage.pour / total) * 100)
}

function getPourcentageContre(sondage) {
  const total = (sondage.pour || 0) + (sondage.contre || 0)
  return total === 0 ? 0 : Math.round((sondage.contre / total) * 100)
}

// ══ Préoccupations ══
async function chargerPreoccupations() {
  loadingPreoccupations.value = true
  try {
    const response = await api.get('/preoccupations/')
    preoccupations.value = response.data
    preoccupationsFiltrees.value = response.data
    calculerStatsLocalites()
  } catch (error) {
    console.error('Erreur préoccupations:', error)
  } finally {
    loadingPreoccupations.value = false
  }
}

function calculerStatsLocalites() {
  const s = {}
  preoccupations.value.forEach(p => {
    if (p.localite) s[p.localite] = (s[p.localite] || 0) + 1
  })
  statsLocalites.value = Object.entries(s)
    .map(([localite, count]) => ({ localite, count }))
    .sort((a, b) => b.count - a.count)
}

function filtrerPreoccupations() {
  loadingPreoccupations.value = true
  setTimeout(() => {
    preoccupationsFiltrees.value = preoccupations.value.filter(p => {
      const matchLocalite = !localiteSelectionnee.value || p.localite === localiteSelectionnee.value
      const matchCategorie = !categoriePreoccupation.value || p.categorie === categoriePreoccupation.value
      return matchLocalite && matchCategorie
    })
    loadingPreoccupations.value = false
  }, 300)
}

function selectionnerLocalite(localite) {
  localiteSelectionnee.value = localite === localiteSelectionnee.value ? '' : localite
  filtrerPreoccupations()
}

function reinitialiserFiltres() {
  localiteSelectionnee.value = ''
  categoriePreoccupation.value = ''
  preoccupationsFiltrees.value = preoccupations.value
}

function formaterDate(date) {
  if (!date) return ''
  return new Date(date).toLocaleDateString('fr-FR', { day: '2-digit', month: 'short', year: 'numeric' })
}

// ══ IA ══
async function lancerAnalyseIA() {
  if (!loiSelectionneeIA.value) return
  loadingIA.value = true
  analyseIA.value = ''
  try {
    const res = await api.get(`/gemini/analyser/${loiSelectionneeIA.value}/`)
    analyseIA.value = res.data.analyse
  } catch (_error) {
    console.error('Erreur analyse IA:', _error)
    analyseIA.value = "Erreur lors de l'analyse."
  } finally {
    loadingIA.value = false
  }
}

async function resumerLoi(loiId) {
  showModalResume.value = true
  loadingResume.value = true
  resumeIA.value = ''
  try {
    const res = await api.post(`/gemini/resumer/${loiId}/`)
    resumeIA.value = res.data.resume
  } catch (_error) {
    console.error('Erreur résumé IA:', _error)
    resumeIA.value = 'Erreur lors de la génération du résumé.'
  } finally {
    loadingResume.value = false
  }
}

function analyserLoi(loiId) {
  loiSelectionneeIA.value = loiId
  activeSection.value = 'analyse'
  setTimeout(() => lancerAnalyseIA(), 300)
}

function modifierStatut(loi) {
  loiSelectionnee.value = loi
  nouveauStatut.value = loi.statut
  showModalStatut.value = true
}

async function sauvegarderStatut() {
  try {
    await api.patch(`/lois/${loiSelectionnee.value.id}/`, { statut: nouveauStatut.value })
    showModalStatut.value = false
    await chargerDonnees()
  } catch (_error) {
    console.error('Erreur modification statut:', _error)
  }
}

async function creerLoi() {
  errorLoi.value = ''
  successLoi.value = ''
  if (!nouvelleLoi.value.titre || !nouvelleLoi.value.contenu) {
    errorLoi.value = 'Le titre et le contenu sont obligatoires.'
    return
  }
  loadingCreer.value = true
  try {
    const formData = new FormData()
    formData.append('titre', nouvelleLoi.value.titre)
    formData.append('description', nouvelleLoi.value.description)
    formData.append('contenu', nouvelleLoi.value.contenu)
    formData.append('categorie', nouvelleLoi.value.categorie)
    formData.append('statut', nouvelleLoi.value.statut)
    if (nouvelleLoi.value.pdf_file) {
      formData.append('pdf_file', nouvelleLoi.value.pdf_file)
    }

    await api.post('/lois/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    
    successLoi.value = 'Loi créée avec succès !'
    nouvelleLoi.value = { titre: '', description: '', contenu: '', categorie: 'education', statut: 'en_discussion', pdf_file: null }
    await chargerDonnees()
    setTimeout(() => { showModalCreerLoi.value = false; successLoi.value = '' }, 2000)
  } catch (error) {
    errorLoi.value = error.response?.data?.error || 'Erreur lors de la création.'
  } finally {
    loadingCreer.value = false
  }
}

async function exporterPDF() {
  loadingPDF.value = true
  exportSuccess.value = false
  try {
    const res = await api.get('/export/pdf/', { responseType: 'blob' })
    const url = window.URL.createObjectURL(new Blob([res.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', 'rapport_civictech.pdf')
    document.body.appendChild(link)
    link.click()
    link.remove()
    exportSuccess.value = true
  } catch (error) {
    console.error('Erreur export PDF:', error)
  } finally {
    loadingPDF.value = false
  }
}

function seDeconnecter() {
  authStore.deconnexion()
  router.push('/')
}

function statutLabel(statut) {
  const map = {
    en_discussion: 'En discussion', depot: 'Dépôt', commission: 'En Commission', vote: 'En Vote', adapte: 'Adopté', rejete: 'Rejeté', promulgue: 'Promulgué'
  }
  return map[statut] || statut
}

const categories = [
  { value: 'tous', label: 'Toutes catégories' },
  { value: 'gouvernance', label: 'Gouvernance & Institutions' },
  { value: 'economie', label: 'Économie & Finances' },
  { value: 'social', label: 'Affaires Sociales & Famille' },
  { value: 'sante', label: 'Santé Publique' },
  { value: 'transports', label: 'Transports & Infra' },
  { value: 'diplomatie', label: 'Affaires Étrangères' },
  { value: 'autre', label: 'Autre' }
]

function categorieLabel(cat) {
  const c = categories.find(x => x.value === cat)
  return c ? c.label : cat
}

function statutColor(statut) {
  const colors = { depot: '#F47920', commission: '#1565C0', vote: '#7B1FA2', adopte: '#2E7D32', promulgue: '#27ae60', rejete: '#C62828' }
  return colors[statut] || '#888'
}

function getBarWidth(count, total) {
  if (!total) return 0
  return Math.round((count / total) * 100)
}

function formatDate(date) {
  if (!date) return ''
  return new Date(date).toLocaleDateString('fr-FR', { day: 'numeric', month: 'short', year: 'numeric' })
}

onMounted(() => chargerDonnees())
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;800&family=DM+Sans:wght@300;400;500;600;700&display=swap');

* { box-sizing: border-box; margin: 0; padding: 0; }

.dashboard {
  display: flex;
  height: 100vh;
  font-family: 'DM Sans', sans-serif;
  background: #f0f2f5;
  overflow: hidden;
}

/* ═══════ SIDEBAR ═══════ */
.sidebar {
  width: 240px;
  background: #0d1b2a;
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
  border-right: 1px solid rgba(255,255,255,0.08);
}

.sidebar-logo {
  padding: 24px 20px;
  font-family: 'Playfair Display', serif;
  font-size: 20px;
  font-weight: 800;
  border-bottom: 1px solid rgba(255,255,255,0.08);
}

.logo-civic { color: #F47920; }
.logo-tech { color: #009A44; }

.sidebar-nav {
  flex: 1;
  padding: 16px 12px;
  display: flex;
  flex-direction: column;
  gap: 4px;
  overflow-y: auto;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 11px 14px;
  border-radius: 10px;
  border: none;
  background: transparent;
  color: rgba(255,255,255,0.55);
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  text-align: left;
  transition: all 0.2s;
  font-family: 'DM Sans', sans-serif;
}

.nav-item:hover { background: rgba(255,255,255,0.06); color: rgba(255,255,255,0.9); }
.nav-item.active { background: rgba(244,121,32,0.15); color: #F47920; font-weight: 600; }

.nav-icon { font-size: 18px; flex-shrink: 0; }
.nav-label { flex: 1; }

.nav-badge {
  background: #e53e3e;
  color: white;
  font-size: 10px;
  padding: 2px 7px;
  border-radius: 50px;
  font-weight: 700;
}

.sidebar-user {
  padding: 16px;
  border-top: 1px solid rgba(255,255,255,0.08);
  display: flex;
  align-items: center;
  gap: 10px;
}

.user-avatar {
  width: 36px; height: 36px;
  background: #F47920;
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  color: white; font-weight: 700; font-size: 15px;
  flex-shrink: 0;
}

.user-info { flex: 1; min-width: 0; }
.user-name { font-size: 13px; font-weight: 600; color: white; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.user-role { font-size: 11px; color: rgba(255,255,255,0.4); }

.btn-logout {
  background: rgba(255,255,255,0.08);
  border: none; border-radius: 8px;
  padding: 6px 8px; cursor: pointer;
  color: rgba(255,255,255,0.5);
  font-size: 14px; transition: all 0.2s;
}
.btn-logout:hover { background: rgba(229,62,62,0.2); color: #e53e3e; }

/* ═══════ MAIN CONTENT ═══════ */
.main-content {
  flex: 1;
  overflow-y: auto;
  padding: 28px;
  position: relative;
}

.content-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 28px;
}

.page-title {
  font-family: 'Playfair Display', serif;
  font-size: 26px; font-weight: 700;
  color: #1A1A2E; margin-bottom: 4px;
}

.page-subtitle { font-size: 13px; color: #888; }

.btn-refresh {
  padding: 10px 20px;
  background: white;
  border: 2px solid #eee;
  border-radius: 10px;
  font-size: 13px; font-weight: 600;
  cursor: pointer; color: #555;
  font-family: 'DM Sans', sans-serif;
  transition: all 0.3s;
}
.btn-refresh:hover { border-color: #F47920; color: #F47920; }

.loading-overlay {
  display: flex; flex-direction: column;
  align-items: center; justify-content: center;
  padding: 80px; color: #888;
}

.spinner {
  width: 36px; height: 36px;
  border: 3px solid #eee;
  border-top-color: #F47920;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
  margin-bottom: 12px;
}

@keyframes spin { to { transform: rotate(360deg); } }

/* ═══════ STATS ═══════ */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 20px;
}

.stat-card {
  background: white;
  border-radius: 16px;
  padding: 20px;
  display: flex;
  gap: 16px;
  align-items: center;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
  border-left: 4px solid transparent;
  transition: all 0.3s;
}

.stat-card:hover { transform: translateY(-3px); box-shadow: 0 8px 25px rgba(0,0,0,0.1); }
.stat-card.orange { border-left-color: #F47920; }
.stat-card.green { border-left-color: #009A44; }
.stat-card.blue { border-left-color: #1565C0; }
.stat-card.purple { border-left-color: #7B1FA2; }

.stat-label { font-size: 11px; color: #888; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 4px; }
.stat-value { font-size: 28px; font-weight: 800; color: #1A1A2E; line-height: 1; margin-bottom: 4px; }
.stat-sub { font-size: 11px; color: #aaa; }

.dashboard-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }

.card {
  background: white;
  border-radius: 16px;
  padding: 22px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
}

.mt-20 { margin-top: 16px; }

.card-title { font-size: 15px; font-weight: 700; color: #1A1A2E; margin-bottom: 18px; }
.card-desc { font-size: 13px; color: #888; margin-bottom: 20px; }

.statut-list { display: flex; flex-direction: column; gap: 12px; }
.statut-item { display: flex; align-items: center; gap: 12px; }
.statut-left { display: flex; align-items: center; gap: 8px; width: 140px; flex-shrink: 0; }
.statut-dot { width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }
.dot-depot { background: #F47920; }
.dot-commission { background: #1565C0; }
.dot-vote { background: #7B1FA2; }
.dot-adopte { background: #2E7D32; }
.dot-rejete { background: #C62828; }
.statut-name { font-size: 13px; color: #555; font-weight: 500; }
.statut-right { flex: 1; display: flex; align-items: center; gap: 10px; }
.statut-bar-wrap { flex: 1; height: 8px; background: #f0f0f0; border-radius: 50px; overflow: hidden; }
.statut-bar-fill { height: 100%; border-radius: 50px; transition: width 0.8s ease; }
.statut-count { font-size: 13px; font-weight: 700; color: #1A1A2E; width: 24px; text-align: right; }

.top-lois-list { display: flex; flex-direction: column; gap: 12px; }
.top-loi-item { display: flex; align-items: center; gap: 12px; padding: 10px; background: #f8f9fa; border-radius: 10px; transition: all 0.3s; }
.top-loi-item:hover { background: #FFF3E0; }
.top-rank { width: 28px; height: 28px; background: #F47920; color: white; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 12px; font-weight: 700; flex-shrink: 0; }
.top-info { flex: 1; min-width: 0; }
.top-titre { font-size: 13px; font-weight: 600; color: #1A1A2E; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.top-meta { display: flex; gap: 8px; margin-top: 3px; flex-wrap: wrap; }
.top-statut { font-size: 10px; padding: 2px 8px; border-radius: 50px; font-weight: 600; }
.top-score { font-size: 11px; color: #888; }
.btn-analyse { padding: 6px 12px; background: #F47920; color: white; border: none; border-radius: 8px; font-size: 11px; font-weight: 600; cursor: pointer; flex-shrink: 0; font-family: 'DM Sans', sans-serif; }

.votes-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }
.vote-item { text-align: center; padding: 16px; background: #f8f9fa; border-radius: 12px; }
.vote-label { font-size: 12px; color: #888; margin-bottom: 8px; }
.vote-value { font-size: 28px; font-weight: 800; }
.green-text { color: #009A44; }
.red-text { color: #e53e3e; }
.font-bold { font-weight: 700; }

.actions-bar { display: flex; gap: 12px; margin-bottom: 16px; flex-wrap: wrap; }

.search-input {
  flex: 1; min-width: 200px;
  padding: 11px 16px;
  border: 2px solid #eee; border-radius: 10px;
  font-size: 14px; outline: none;
  font-family: 'DM Sans', sans-serif;
  transition: border-color 0.3s;
}
.search-input:focus { border-color: #F47920; }

.filter-select {
  padding: 11px 16px;
  border: 2px solid #eee; border-radius: 10px;
  font-size: 14px; outline: none;
  font-family: 'DM Sans', sans-serif;
  background: white; cursor: pointer;
}

.btn-creer {
  padding: 11px 22px;
  background: #F47920; color: white;
  border: none; border-radius: 10px;
  font-size: 14px; font-weight: 600;
  cursor: pointer; white-space: nowrap;
  font-family: 'DM Sans', sans-serif;
  transition: all 0.3s;
}
.btn-creer:hover:not(:disabled) { background: #e06010; }
.btn-creer:disabled { opacity: 0.6; cursor: not-allowed; }

.btn-reinit {
  padding: 11px 22px;
  background: transparent;
  border: 2px solid #F47920;
  color: #F47920;
  border-radius: 10px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  white-space: nowrap;
  font-family: 'DM Sans', sans-serif;
  transition: all 0.3s;
}
.btn-reinit:hover { background: #F47920; color: white; }

.data-table { width: 100%; border-collapse: collapse; }
.data-table th { padding: 12px 14px; text-align: left; font-size: 11px; font-weight: 700; color: #888; text-transform: uppercase; letter-spacing: 0.5px; border-bottom: 2px solid #f0f0f0; }
.data-table td { padding: 14px; font-size: 13px; color: #333; border-bottom: 1px solid #f8f8f8; }
.data-table tr:hover td { background: #fafafa; }

.td-id { color: #aaa; font-weight: 600; width: 40px; }
.td-titre { font-weight: 600; color: #1A1A2E; max-width: 250px; }
.td-date { color: #888; }
.td-score { font-weight: 600; }

.tag-statut { padding: 4px 10px; border-radius: 50px; font-size: 11px; font-weight: 600; }
.statut-en_discussion { background: #E0F7FA; color: #00838F; }
.statut-depot { background: #FFF3E0; color: #F47920; }
.statut-commission { background: #E3F2FD; color: #1565C0; }
.statut-vote { background: #F3E5F5; color: #7B1FA2; }
.statut-adopte { background: #E8F5E9; color: #2E7D32; }
.statut-rejete { background: #FFEBEE; color: #C62828; }

.tag-categorie { padding: 4px 10px; background: #f5f5f5; border-radius: 50px; font-size: 11px; color: #777; }

.action-btns { display: flex; gap: 6px; }
.btn-action { padding: 6px 10px; border: none; border-radius: 8px; cursor: pointer; font-size: 14px; transition: all 0.2s; }
.btn-action.edit { background: #FFF3E0; }
.btn-action.edit:hover { background: #F47920; color: white; }
.btn-action.analyse { background: #E3F2FD; }
.btn-action.analyse:hover { background: #1565C0; color: white; }
.btn-action.resume { background: #E8F5E9; }
.btn-action.resume:hover { background: #009A44; color: white; }

.empty-table { text-align: center; padding: 30px; color: #aaa; font-size: 14px; }

.ia-section { display: flex; gap: 12px; margin-bottom: 16px; flex-wrap: wrap; }
.ia-result { background: #f8f9fa; border-radius: 12px; padding: 16px; border-left: 4px solid #F47920; }
.ia-result h4 { font-size: 14px; font-weight: 700; color: #1A1A2E; margin-bottom: 10px; }
.ia-result p { font-size: 13px; color: #555; line-height: 1.7; white-space: pre-line; }

.localite-filtres { display: flex; flex-wrap: wrap; gap: 12px; align-items: center; margin-bottom: 24px; }

.localite-stats-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(190px, 1fr)); gap: 12px; margin-bottom: 24px; }
.localite-stat-card { display: flex; align-items: center; gap: 12px; padding: 14px 16px; background: #f9f9f9; border: 2px solid #e0e0e0; border-radius: 12px; cursor: pointer; transition: all 0.3s ease; }
.localite-stat-card:hover { border-color: #F47920; background: #fff8f3; transform: translateY(-2px); box-shadow: 0 4px 12px rgba(244,121,32,0.15); }
.localite-stat-card.active { border-color: #F47920; background: linear-gradient(135deg, rgba(244,121,32,0.08), rgba(244,121,32,0.15)); }
.localite-stat-info { display: flex; flex-direction: column; }
.localite-nom { font-size: 14px; font-weight: 700; color: #1A1A2E; }
.localite-count { font-size: 12px; color: #F47920; font-weight: 600; margin-top: 2px; }

.preoccupations-liste { display: flex; flex-direction: column; gap: 14px; margin-top: 8px; }
.preoccupation-item { background: #ffffff; border: 1px solid #ebebeb; border-left: 4px solid #F47920; border-radius: 12px; padding: 18px 20px; transition: box-shadow 0.3s ease; }
.preoccupation-item:hover { box-shadow: 0 4px 16px rgba(0,0,0,0.07); }
.preoc-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; flex-wrap: wrap; gap: 8px; }
.preoc-left { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
.preoc-badge-localite { background: #0d1b2a; color: white; padding: 4px 12px; border-radius: 20px; font-size: 11px; font-weight: 600; }
.preoc-badge-categorie { background: rgba(244,121,32,0.12); color: #F47920; padding: 4px 12px; border-radius: 20px; font-size: 11px; font-weight: 600; text-transform: capitalize; }
.preoc-date { font-size: 12px; color: #aaa; }
.preoc-titre { font-size: 15px; font-weight: 700; color: #1A1A2E; margin: 0 0 8px 0; }
.preoc-description { font-size: 13px; color: #666; line-height: 1.6; margin: 0 0 12px 0; }
.preoc-footer { display: flex; align-items: center; }
.preoc-citoyen { font-size: 12px; color: #999; font-style: italic; }

.loading-state { display: flex; align-items: center; justify-content: center; gap: 12px; padding: 40px; color: #888; font-size: 14px; }
.empty-state { text-align: center; padding: 40px; color: #bbb; font-size: 14px; background: #f9f9f9; border-radius: 12px; border: 2px dashed #e8e8e8; margin-top: 8px; }

.categorie-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; }
.categorie-card { text-align: center; padding: 16px; background: #f8f9fa; border-radius: 12px; border-top: 3px solid #F47920; }
.cat-count { font-size: 28px; font-weight: 800; color: #F47920; }
.cat-name { font-size: 12px; color: #888; text-transform: capitalize; margin-top: 4px; }

.export-preview { display: flex; gap: 20px; background: #f8f9fa; border-radius: 14px; padding: 24px; margin-bottom: 24px; }
.preview-info h4 { font-size: 16px; font-weight: 700; color: #1A1A2E; margin-bottom: 6px; }
.preview-info p { font-size: 13px; color: #888; margin-bottom: 12px; }
.preview-info ul { list-style: none; display: flex; flex-direction: column; gap: 6px; }
.preview-info ul li { font-size: 13px; color: #555; }

.btn-export { padding: 14px 32px; background: linear-gradient(135deg, #F47920, #e06010); color: white; border: none; border-radius: 12px; font-size: 15px; font-weight: 600; cursor: pointer; font-family: 'DM Sans', sans-serif; transition: all 0.3s; }
.btn-export:hover:not(:disabled) { transform: translateY(-2px); box-shadow: 0 8px 20px rgba(244,121,32,0.4); }
.btn-export:disabled { opacity: 0.6; cursor: not-allowed; }
.export-success { color: #009A44; font-size: 14px; font-weight: 600; margin-top: 14px; }

/* ═══════ SONDAGES PARLEMENTAIRE ═══════ */
.sondage-actions-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  flex-wrap: wrap;
  gap: 12px;
}

.sondage-section-title {
  font-family: 'Playfair Display', serif;
  font-size: 20px;
  font-weight: 700;
  color: #1A1A2E;
}

.sondage-section-sub {
  font-size: 13px;
  color: #888;
  margin-top: 2px;
}

.sondages-parl-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}

.sondage-parl-card {
  background: white;
  border-radius: 16px;
  padding: 22px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
  border: 1px solid #f0f0f0;
  transition: box-shadow 0.3s ease;
}

.sondage-parl-card:hover {
  box-shadow: 0 6px 20px rgba(0,0,0,0.09);
}

.sondage-parl-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 14px;
}

.sondage-parl-date {
  font-size: 11px;
  color: #aaa;
  margin-bottom: 4px;
}

.sondage-parl-loi {
  font-size: 11px;
  background: #FFF3E0;
  color: #F47920;
  padding: 3px 10px;
  border-radius: 20px;
  font-weight: 600;
}

.sondage-total-badge {
  background: #f0f2f5;
  color: #555;
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 600;
  white-space: nowrap;
}

.sondage-parl-question {
  font-size: 15px;
  font-weight: 700;
  color: #1A1A2E;
  line-height: 1.4;
  margin-bottom: 18px;
}

.sondage-parl-results {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 18px;
}

.sondage-parl-row {
  display: flex;
  align-items: center;
  gap: 8px;
}

.sondage-parl-label {
  font-size: 12px;
  font-weight: 600;
  width: 55px;
  flex-shrink: 0;
}

.pour-label { color: #333; }
.contre-label { color: #333; }

.sondage-parl-bar-wrap {
  flex: 1;
  height: 8px;
  background: #f0f0f0;
  border-radius: 50px;
  overflow: hidden;
}

.sondage-parl-fill {
  height: 100%;
  border-radius: 50px;
  transition: width 0.8s ease;
}

.sondage-parl-fill.pour-fill { background: #009A44; }
.sondage-parl-fill.contre-fill { background: #333; }

.sondage-parl-pct {
  font-size: 12px;
  font-weight: 700;
  color: #333;
  width: 35px;
  text-align: right;
  flex-shrink: 0;
}

.sondage-parl-nb {
  font-size: 11px;
  color: #aaa;
  width: 30px;
  flex-shrink: 0;
}

/* ══ BOUTON SYNTHÈSE IA ══ */
.btn-synthese-ia {
  width: 100%;
  padding: 11px;
  background: #0d1b2a;
  color: white;
  border: none;
  border-radius: 10px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  font-family: 'DM Sans', sans-serif;
  transition: all 0.3s ease;
  margin-bottom: 14px;
}



.btn-synthese-ia:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* ══ RÉSULTAT SYNTHÈSE ══ */
.synthese-result {
  background: #f8f9fa;
  border-radius: 12px;
  padding: 16px;
  border-left: 4px solid #0d1b2a;
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(-6px); }
  to { opacity: 1; transform: translateY(0); }
}

.synthese-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 10px;
}

.synthese-icon { font-size: 18px; }

.synthese-title {
  font-size: 11px;
  font-weight: 700;
  color: #0d1b2a;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.synthese-text {
  font-size: 13px;
  color: #444;
  line-height: 1.7;
  white-space: pre-line;
}

/* ═══════ MODAL ═══════ */
.modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.5); display: flex; align-items: center; justify-content: center; z-index: 1000; backdrop-filter: blur(4px); }
.modal-box { background: white; border-radius: 20px; padding: 32px; width: 90%; max-width: 440px; box-shadow: 0 30px 60px rgba(0,0,0,0.2); max-height: 90vh; overflow-y: auto; }
.modal-box.large { max-width: 620px; }
.modal-title { font-size: 18px; font-weight: 700; color: #1A1A2E; margin-bottom: 6px; }
.modal-subtitle { font-size: 13px; color: #888; margin-bottom: 20px; }
.form-group { margin-bottom: 16px; }
.form-group label { display: block; font-size: 12px; font-weight: 600; color: #555; margin-bottom: 6px; text-transform: uppercase; letter-spacing: 0.5px; }
.form-row { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.modal-input, .modal-textarea { width: 100%; padding: 11px 14px; border: 2px solid #eee; border-radius: 10px; font-size: 14px; outline: none; font-family: 'DM Sans', sans-serif; transition: border-color 0.3s; }
.modal-input:focus, .modal-textarea:focus { border-color: #F47920; }
.modal-textarea { resize: vertical; }
.modal-actions { display: flex; gap: 12px; margin-top: 20px; }
.btn-cancel { padding: 11px 22px; background: #f5f5f5; color: #555; border: none; border-radius: 10px; font-size: 14px; font-weight: 600; cursor: pointer; font-family: 'DM Sans', sans-serif; }
.score-badge { background: #F47920; color: white; padding: 3px 10px; border-radius: 50px; font-size: 12px; font-weight: 700; }
.error-msg { color: #e53e3e; font-size: 13px; padding: 10px 14px; background: #fff5f5; border-radius: 8px; border-left: 3px solid #e53e3e; margin-bottom: 10px; }
.success-msg { color: #009A44; font-size: 13px; padding: 10px 14px; background: #f0fff4; border-radius: 8px; border-left: 3px solid #009A44; margin-bottom: 10px; }
.resume-content { font-size: 13px; color: #555; line-height: 1.7; white-space: pre-line; background: #f8f9fa; padding: 16px; border-radius: 10px; }
.loading-ia { text-align: center; padding: 30px; color: #888; }
</style>