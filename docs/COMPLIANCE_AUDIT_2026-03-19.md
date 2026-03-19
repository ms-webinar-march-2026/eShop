# eShop — Rapport d'Audit de Conformité
**Date :** 19 mars 2026 | **Version :** 1.0 | **Classification :** Confidentiel — usage interne restreint

---

## Score Global : 26 / 100 🔴 NON-CONFORME CRITIQUE

| Domaine | Score | Statut |
|---------|-------|--------|
| PCI-DSS v4.0 | **18 / 100** | 🔴 Critique |
| RGPD / CNIL | **27 / 100** | 🔴 Critique |
| Sécurité Applicative (OWASP) | **26 / 100** | 🔴 Critique |
| Sapin II | **40 / 100** | 🟠 Élevé |

> **Ce dépôt ne peut pas être déployé en production avec des données de paiement réelles dans son état actuel.**

---

## Risques CRITIQUES (4)

### R01 — CVV stocké en base de données
- **Fichier :** `src/Identity.API/Models/ApplicationUser.cs`
- **Violation :** PCI DSS §3.2.1 — interdit le stockage du CVV après autorisation, même chiffré
- **Impact :** Engagement de la responsabilité pénale de la société · Révocation de l'acceptation carte possible

### R02 — CVV propagé dans chaque token JWT
- **Fichier :** `src/Identity.API/Services/ProfileService.cs` (L66-70)
- **Code :** `claims.Add(new Claim("card_security_number", user.SecurityNumber));`
- **Violation :** PCI DSS §3.2.1 — CVV transit dans navigateur, MAUI, logs OTLP

### R03 — Numéro de carte (PAN) en clair en base SQL
- **Fichier :** `src/Ordering.Infrastructure/EntityConfigurations/PaymentMethodEntityTypeConfiguration.cs` (L24-30)
- **Violation :** PCI DSS §3.4 — le PAN doit être rendu illisible (tokenisation ou chiffrement fort)

### R04 — Clé RSA privée commitée dans Git
- **Fichier :** `src/Identity.API/tempkey.jwk` — clé RSA 2048-bit complète (D, P, Q, DP, DQ, QI)
- **Config :** `KeyManagement.Enabled = false` + `AddDeveloperSigningCredential()`
- **Impact :** Tout lecteur du dépôt peut forger des JWT admin · **CVSS 9.9**

### R05 — 6 secrets OAuth en dur (`"secret"`)
- **Fichiers :** `Config.cs` (L52, L82, L118), `WebApp/Extensions.cs` (L78), `WebhookClient/Extensions.cs` (L54), `ClientApp/SettingsService.cs` (L15)
- **Violation :** OWASP A07 — secrets commités = compromise totale

---

## Risques ÉLEVÉS (9)

| ID | Titre | Fichier | Référence |
|----|-------|---------|-----------|
| R06 | CVV dans logs structurés | `Ordering.API/Behaviors/LoggingBehavior.cs:9` | PCI §10.3.3 |
| R07 | OAuth Implicit Grant (déprécié) | `Identity.API/Configuration/Config.cs:148` | OAuth 2.1 |
| R08 | PKCE désactivé | `Identity.API/Configuration/Config.cs:90` | OAuth 2.1 |
| R09 | `ValidateAudience=false` | `eShop.ServiceDefaults/AuthenticationExtensions.cs:49` | OWASP A07 |
| R10 | `RequireHttpsMetadata=false` (×3 services) | `AuthenticationExtensions.cs:39` | OWASP A02 |
| R11 | Ship/Cancel sans contrôle de rôle | `Ordering.API/Apis/OrdersApi.cs:8` | OWASP A01 |
| R12 | Aucun endpoint droit à l'effacement | Recherche exhaustive → 0 résultat | RGPD Art. 17 |
| R13 | Excès de PII dans les JWT | `Identity.API/Services/ProfileService.cs:56` | RGPD Art. 5(1)(c) |
| R14 | Stub paiement `PaymentSucceeded=true` | `PaymentProcessor/appsettings.json:12` | Risque métier |

---

## Risques MOYENS (5)

| ID | Titre | Référence |
|----|-------|-----------|
| R15 | Aucune bannière consentement cookies | RGPD Art. 7 |
| R16 | Aucune politique de rétention (Redis sans TTL) | RGPD Art. 5(1)(e) |
| R17 | Absence CSP/X-Frame-Options sur WebApp | OWASP A05 |
| R18 | Aucun workflow approbation Sapin II | Loi 2016-1691 Art. 17 |
| R19 | Paquets pré-release en production | Stabilité / supply-chain |

---

## Plan de Remédiation 30 / 60 / 90 Jours

### 🔴 30 Jours — Actions immédiates

| Délai | Action | Priorité |
|-------|--------|----------|
| J0-5 | Révoquer `tempkey.jwk` · Invalider tous les tokens | P0 |
| J0-5 | Retirer `card_security_number` du `ProfileService` | P0 |
| J0-5 | Remplacer les 6 secrets `"secret"` (Azure Key Vault) | P0 |
| J5-15 | Tokeniser le PAN via PSP certifié (Stripe/Adyen) | P0 |
| J5-15 | Masquer `CardSecurityNumber` dans `LoggingBehavior` | P0 |
| J5-20 | `ValidateAudience=true` + audiences par microservice | P1 |
| J5-20 | `RequireHttpsMetadata=true` dans tous les envs | P1 |
| J15-30 | Migrer Implicit Grant → Auth Code + PKCE | P1 |

### 🟠 60 Jours — Remédiation structurelle

| Délai | Action | Priorité |
|-------|--------|----------|
| J30-40 | RBAC sur Ship/Cancel : `RequireAuthorization(Roles="admin")` | P1 |
| J30-40 | `RequirePkce=true` pour le client webapp | P1 |
| J30-50 | Middleware sécurité WebApp (CSP, X-Frame-Options, HSTS) | P1 |
| J40-50 | Endpoint `DELETE /api/users/{id}` (cascade toutes BDD) | P2 |
| J40-55 | Bannière consentement cookies conforme CNIL | P2 |
| J50-60 | TTL Redis pour les paniers + job de purge | P2 |
| J50-60 | `KeyManagement.Enabled=true` dans Duende IdentityServer | P1 |

### 🟡 90 Jours — Conformité durable

| Délai | Action | Priorité |
|-------|--------|----------|
| J60-75 | Audit PCI-DSS formel par QSA agréé | P1 |
| J60-75 | Cartographie RGPD + registre des traitements | P2 |
| J70-80 | Workflow approbation Sapin II pour commandes > seuil | P2 |
| J70-85 | MFA (TOTP/WebAuthn) pour checkout et ops sensibles | P2 |
| J75-85 | SAST/DAST en CI/CD (OWASP ZAP, Trivy, Semgrep) | P2 |
| J80-90 | Veille réglementaire automatisée + revue trimestrielle | P3 |

---

## Décisions Attendues du Comité de Direction

1. **[IMMÉDIAT]** Autoriser la révocation de la clé JWT de production (interruption < 30 min)
2. **[IMMÉDIAT]** Allouer 3 devs senior pendant 30 jours (1 expert sécurité + 2 backend)
3. **[J15]** Mandater un QSA PCI-DSS pour audit formel (budget : 25-50k€)
4. **[J30]** Signer un contrat PSP certifié PCI (Stripe ou Adyen)
5. **[J45]** Désigner un DPO opérationnel pour la mise en conformité RGPD
6. **[J60]** Valider le budget global estimé : **80-150k€**

> **Comparaison du coût de la remédiation vs. pénalités potentielles :**
> - Amendes CNIL : jusqu'à **20M€ ou 4% du CA mondial**
> - Pénalités PCI-DSS : jusqu'à **100 000 USD/mois** + révocation acceptation carte

---

## Livrables Ce PR

| Fichier | Description |
|---------|-------------|
| `docs/eShop_Compliance_Audit_2026-03-19.pptx` | Présentation exécutive (17 slides) |
| `docs/generate_compliance_report.py` | Script Python de génération du rapport |
| `docs/COMPLIANCE_AUDIT_2026-03-19.md` | Ce document — résumé technique |

---

## Méthodologie

- **Périmètre :** Analyse statique complète du code source (pas de test dynamique)
- **Référentiels :** PCI-DSS v4.0, RGPD 2016/679, Loi Sapin II 2016-1691, OWASP Top 10 2021
- **Scoring :** CVSS v3.1 estimé + pondération par domaine (PCI 35%, RGPD 30%, AppSec 25%, Sapin II 10%)
- **Outils :** Analyse manuelle du code + grep exhaustif sur mots-clés sensibles
- **Limitations :** Les tests de pénétration dynamiques (DAST) et l'examen de l'infrastructure de déploiement sont hors périmètre de cet audit

---

*Rapport préparé par l'équipe Sécurité & Conformité · Mars 2026 · Confidentiel*
