# MeineRezeptwelt 🍽️

MeineRezeptwelt ist eine selbst gehostete Rezeptverwaltung mit moderner,
mobilfreundlicher Oberfläche.

## Funktionen

- Eigene Rezepte verwalten
- Rezeptbilder aufnehmen und hochladen
- Zutaten und Zubereitung speichern
- Kategorien und Favoriten
- Portionsverwaltung
- Einkaufsliste
- Rezepte teilen und drucken
- Heller und dunkler Darstellungsmodus

## Technologie

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- HTML, CSS und JavaScript
- Docker und Docker Compose
- Nginx

## Installation

Voraussetzungen: Docker und Docker Compose.

1. Repository herunterladen.
2. Konfigurationsdateien erstellen:

   cp .env.example .env
   cp backend/.env.example backend/.env

3. In beiden Dateien eigene Zugangsdaten eintragen.
   Das Datenbankpasswort muss übereinstimmen.

4. Anwendung starten:

   docker compose up -d --build

5. Im Browser öffnen:

   http://localhost:8081

## Daten und Backups

Rezeptdaten und Bilder werden lokal gespeichert.
Das Verzeichnis `data/` enthält die Datenbank und Uploads.
Dieses Verzeichnis sollte regelmäßig gesichert werden.

## Lizenz

Dieses Projekt steht unter der MIT-Lizenz.
Siehe LICENSE.
