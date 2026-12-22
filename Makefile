# Sonim brand system — build targets. Requires Python 3.10+, Node 18+, Playwright (Chromium).
# Akzidenz-Grotesk Pro is embedded from library/src/fonts/ (no system fonts needed).

.PHONY: all assets library whitepaper finals editor docx icons qa check

all: assets library whitepaper editor check

assets:           ## official client assets (Icons/, Logo/) -> brand/icons/all.json + brand/logo/sonim-nexa-lockup.svg
	python3 brand/import_client_assets.py

icons:            ## regenerate the Tabler-based brand/icons/*.svg + icons.json, then the merged set
	python3 brand/icons/make_icons.py
	python3 brand/import_client_assets.py

library:          ## library/dist/Sonim_Brand_Template_Library.html
	python3 library/src/build.py

whitepaper:       ## PDFs for the white paper, blank template and design system
	node whitepaper/scripts/render.js whitepaper/src/Sonim_EMS_Whitepaper.html whitepaper/dist/Sonim_EMS_Whitepaper_Connected_Care_in_Motion.pdf
	node whitepaper/scripts/render.js whitepaper/src/Sonim_Inova_Whitepaper.html whitepaper/dist/Sonim_Inova_Whitepaper_Healthcare_Resilience.pdf
	node whitepaper/scripts/render.js whitepaper/src/Sonim_Radio_Replacement_Whitepaper.html whitepaper/dist/Sonim_Radio_Replacement_Whitepaper.pdf
	node whitepaper/scripts/render.js whitepaper/src/Sonim_Radio_Replacement_Whitepaper_V2.html whitepaper/dist/Sonim_Radio_Replacement_Whitepaper_V2.pdf
	node whitepaper/scripts/render.js whitepaper/src/Sonim_Radio_Replacement_Whitepaper_V3.html whitepaper/dist/Sonim_Radio_Replacement_Whitepaper_V3.pdf
	node whitepaper/scripts/paginate.js whitepaper/src/case-studies/disney-marathon.html
	node whitepaper/scripts/render.js whitepaper/src/Sonim_CaseStudy_Disney_Marathon.html whitepaper/dist/Sonim_CaseStudy_Disney_Marathon.pdf
	node whitepaper/scripts/render.js whitepaper/src/Sonim_CSR_Report_2026.html whitepaper/dist/Sonim_Corporate_Sustainability_Report_2026.pdf
	node whitepaper/scripts/render.js whitepaper/src/whitepaper-template.html whitepaper/dist/Sonim_Whitepaper_Template_Blank.pdf
	node whitepaper/scripts/render.js whitepaper/src/design-system.html whitepaper/dist/Sonim_Whitepaper_Design_System.pdf "" .sheet
	rm -f whitepaper/src/*.built.html

finals:           ## re-import the approved Illustrator finals (reference/) as editable page sources
	python3.13 whitepaper/scripts/pdf2html.py "reference/Ambulance EMS White Paper V7 01/Ambulance EMS White Paper V7 01.pdf" whitepaper/src/Sonim_EMS_Whitepaper.html ems "Connected care in motion — Sonim white paper"
	node whitepaper/scripts/fit_text.js whitepaper/src/Sonim_EMS_Whitepaper.html
	python3.13 whitepaper/scripts/pdf2html.py "reference/Inova and FirstNet Whitepaper V3/Inova and FirstNet White Paper V3.pdf" whitepaper/src/Sonim_Inova_Whitepaper.html inova "Enhancing healthcare resilience — Sonim white paper"
	node whitepaper/scripts/fit_text.js whitepaper/src/Sonim_Inova_Whitepaper.html
	python3.13 whitepaper/scripts/pdf2html.py "reference/Radio Replacement Whitepaper V1/Radio_Replacement_Whitepaper_V1.pdf" whitepaper/src/Sonim_Radio_Replacement_Whitepaper.html rr "Radio replacement — Sonim white paper"
	node whitepaper/scripts/fit_text.js whitepaper/src/Sonim_Radio_Replacement_Whitepaper.html
	python3.13 whitepaper/scripts/pdf2html.py "reference/CSR Report 2026 V2.2/Sonim_Corporate_Sustainability_Report_2026_V2.2.pdf" whitepaper/src/Sonim_CSR_Report_2026.html csr "Corporate sustainability report 2026 — Sonim"
	node whitepaper/scripts/fit_text.js whitepaper/src/Sonim_CSR_Report_2026.html
	python3.13 whitepaper/scripts/rr_page3.py whitepaper/src/Sonim_Radio_Replacement_Whitepaper.html

editor:           ## whitepaper/dist/Sonim_EMS_Whitepaper_EDITOR.html
	python3 whitepaper/scripts/build_editor.py

docx:             ## clean content-only Word version of the white paper
	node whitepaper/scripts/build_docx.js

qa:               ## screenshots + checks into .qa/
	node library/src/shots.js && node library/src/qa.js
	node whitepaper/scripts/test_editor.js && node whitepaper/scripts/test_auto.js && node whitepaper/scripts/test_save.js

check:            ## layout audit: fails on text < 12 px, bold < 16 px, clipped/covered/overlapping text, crowded footers, margins
	node library/src/audit.js
	node whitepaper/scripts/audit.js
