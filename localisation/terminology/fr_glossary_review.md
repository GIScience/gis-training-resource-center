# French translations compared with the project glossary

Checked on 20 December 2026. The check covers:

- the 59 translated French pages in `content/fr`, mostly Modules 1–4;
- the 146 French XLIFF files uploaded to Crowdin, about 11,800 segments.

For each page or file, the check lists glossary concepts whose English term appears in the English
text while none of the concept's French terms or synonyms appears in the French text. Inline code
(QGIS labels) was left out. The full lists, with the affected files, are in
`fr_glossary_check_crowdin.csv` and `fr_glossary_check_repo.csv`.

Many hits are not real problems. They come from:

- word forms, such as *graduée* for *gradué*, or *contient*/*croisent* for *contenir*/*croise*;
- short general words: *point*, *field*, *value*, *remove*, *properties*;
- different senses of the same word, for example the GoPro "clip".

These are left out below.

## 1. Pages agree with each other, the glossary differs

Here it is probably the glossary that should change. Add the page wording as the main term or as
a synonym.

| English | Glossary (fr) | Pages use | How widespread |
|---|---|---|---|
| attribute table | table d'attributs | **table attributaire** | ~150 uses, 70 of 72 Crowdin files. The glossary itself uses *table attributaire* in "Open Attribute table" (concepts 247–249). |
| Focus Group (exercise header) | Groupe de discussion | **Groupe cible** / Public cible | All 15 files. The header means the target group (GIS level), so the pages are right and the glossary entry is a mistranslation. |
| satellite imagery | imagerie satellitaire | **images satellites** | All 17 Crowdin files and 7 repo pages. |
| healthsite | site de santé | **structures de santé** | 10 of 13 files. |
| vector layer | couche vectorielle | **couche vecteur** (as in the QGIS menu "Ajouter une couche vecteur") | 19 of 33 files. Both are in use. |
| Buffer | zone tampon / buffer | **tampon** (QGIS tool name, "tampon de texte") | 15 of 25 files. Add *tampon* as a synonym. |
| settlement | localité | **établissements humains** (data), localités (map labels) | Both are right in context. Add *établissements humains*. |
| currentness | actualité des données | Actualité (heading) | 4 files; no change needed. |

Typos in the glossary itself:

- "Supprimer les entit**ées** sélectionnées" should be *entités*.
- "est **á** l'intérieur" should be *à*.

## 2. Pages use different wordings: choose one

| English | Glossary (fr) | Wordings found |
|---|---|---|
| Map canvas | zone de carte | *canevas cartographique* (Crowdin batches, 34 files); *zone de carte* (older repo pages, 15 uses) |
| Exercise Track | parcours d'exercice | *piste d'exercice(s)* (older pages, 18 uses); *parcours* (newer pages) |
| follow-along exercise | exercice guidé | *exercice guidé*; *pas à pas* / "Suivi pas à pas" (15 files) |
| Color ramp | rampe de couleurs | *dégradé de couleur*, *palette de couleurs*, *rampe* |
| Clip | Couper / découpage | *Découper* (tool name in several exercises) |
| Conduct the training | Animer la formation | *Conduire la formation*, "Conduite de la formation" |
| Trainers Corner; Instructions for the trainers | espace formateurs; instructions pour les formateurs | Inclusive forms *Espace formateur·rice*, *formateur·rice·s*, mixed with the plain forms |
| facilitator | facilitateur | *animateur* (Sketch Map Tool exercises) |
| wrap-up | conclusion | *Clôture*, *synthèse*, *Fin de la formation* |
| IFRC | Fédération internationale … / IFRC | *FICR*, the official French acronym (Module 4 operation maps and others), next to *IFRC* |
| Historical Impact Assessment | évaluation d'impact historique | *Évaluation des impacts historiques* |
| These skills are relevant for; Relevant Wiki Articles | Ces compétences sont utiles pour; articles Wiki pertinents | *pertinentes pour*, "Compétences visées"; *Articles wiki associés* |

Decisions needed:

- **Inclusive writing.** Use *formateur·rice* throughout or the plain form throughout, and record
  the choice in the glossary.
- **IFRC or FICR** in French running text.

## 3. English left in the French text

These should be translated whatever the glossary says. Most are in the older French that was
imported from the repo (Modules 1–3) and in one draft page.

| File | English left |
|---|---|
| en_module_3_public_health_ex_1 | "Input layer", "148 features" |
| en_qgis_module_5_ex1, en_qgis_module_5_mdg_aa_ex_1, en_qgis_non_spatial_tools, en_qgis_non_spatial_tools_ex2 | "Input layer" |
| en_qgis_module_3_ex5 | Processing Toolbox, toolbox, Extract by Location, Select by Location, Open Attribute table |
| en_qgis_m2_ex_3_data_queries | Processing Toolbox |
| en_qgis_module_3_ex6_madagascar, en_qgis_module_3_exercises, en_qgis_data_queries | Extract by Location / Select by Location |
| en_qgis_attribute_table | Open Attribute Table, Zoom to Feature |
| en_qgis_digitalisation_ex | Feature Attribute |
| en_qgis_drought_trigger_somalia | Print Layout |
| en_qgis_module_2_ex_alt | Data Source Manager |
| en_qgis_digitisation | basemap |
| en_module_3_ex_7_georeferencing, en_qgis_attribute_table_wiki, en_qgis_module_5_ex5 | String (field type) |
| en_qgis_m3_ex_5_OLD | Extract by Location, Select by Location (draft page) |

"Plugin(s)" also appears 32 times, where the glossary says *extensions*, the QGIS French label.

## Where to fix

- **Pages managed in Crowdin:** fix them in Crowdin. The download workflow overwrites
  `content/fr`, so changes made only in the repo would be lost.
- **Glossary changes:** edit the term sheet or the glossary CSV, rebuild `glossary.tbx`, then
  clear and re-import the Crowdin glossary, as described in `docs/localisation_ui_terms.md`.
