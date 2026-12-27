# MeineRezeptwelt 🍽️

Eine selbst gehostete, mobilfreundliche Rezeptverwaltung. Speichere deine Rezepte zentral auf deinem eigenen Server und greife im Browser darauf zu.

## Funktionen

- Eigene Rezepte anlegen, bearbeiten und löschen
- Rezeptbilder aufnehmen oder hochladen
- Zutaten und Zubereitung verwalten
- Rezepte kategorisieren und Favoriten markieren
- Portionsgrößen anpassen
- Zutaten zur Einkaufsliste hinzufügen
- Rezepte teilen und drucken
- Helles und dunkles Design

## Vorschau

### Rezeptübersicht

![MeineRezeptwelt – Rezeptübersicht](startseite.webp)

### Rezeptdetails

![MeineRezeptwelt – Rezeptdetail mit Zutaten und Portionsverwaltung](rezept-detail.webp)

### Einkaufsliste

![MeineRezeptwelt – Einkaufsliste](einkaufsliste.webp)

## Technologie

| Bereich | Technologie |
| --- | --- |
| Backend | Python, FastAPI |
| Datenbank | PostgreSQL 17 |
| ORM | SQLAlchemy |
| Frontend | HTML, CSS, JavaScript |
| Webserver | Nginx |
| Bereitstellung | Docker Compose |

## Voraussetzungen

- Ein Linux-Server, NAS oder anderer Docker-fähiger Rechner
- Docker Engine
- Docker Compose Plugin
- Für den Zugriff von anderen Geräten: Netzwerkverbindung zum Server

## Installation

### 1. Repository herunterladen

```bash
git clone https://github.com/Hausi1920/Meine-Rezeptwelt.git
cd Meine-Rezeptwelt
```

### 2. Umgebungsdateien anlegen

```bash
cp .env.example .env
cp backend/.env.example backend/.env
```

Öffne beide Dateien und trage ein eigenes sicheres Datenbankpasswort ein. Das Passwort muss in beiden Dateien identisch sein.

- In `.env`: Wert von `POSTGRES_PASSWORD`
- In `backend/.env`: Passwort innerhalb von `DATABASE_URL`

### 3. Anwendung starten

```bash
docker compose up -d --build
```

Docker Compose startet Datenbank, Backend und Frontend.

### 4. Im Browser öffnen

Auf dem Server:
```text
http://localhost:8081
```

Von einem anderen Gerät im lokalen Netzwerk:
```text
http://SERVER-IP:8081
```

Ersetze `SERVER-IP` durch die lokale IP-Adresse deines Servers.

## Daten und Backups

Die persistenten Daten liegen im Projektverzeichnis:

- `data/postgres/`: PostgreSQL-Datenbank
- `data/uploads/`: hochgeladene Rezeptbilder

Sichere diese Verzeichnisse regelmäßig. Sie enthalten deine persönlichen Rezepte und Bilder. Die Verzeichnisse werden beim ersten Start automatisch durch Docker bzw. das Backend angelegt.

## Aktualisieren

Im Projektverzeichnis:

```bash
git pull
docker compose up -d --build
```

## Sicherheitshinweis

Die Anwendung enthält derzeit keine Benutzeranmeldung. Betreibe sie deshalb nur in einem vertrauenswürdigen lokalen Netzwerk oder über ein entsprechend abgesichertes VPN. Stelle die Ports nicht direkt öffentlich ins Internet. Für einen externen Zugriff sollte zuerst eine geeignete Authentifizierung und HTTPS eingerichtet werden.

## Versionen und Änderungen

Die aktuelle Version und frühere Änderungen findest du im [Changelog](CHANGELOG.md) und unter [GitHub Releases](https://github.com/Hausi1920/Meine-Rezeptwelt/releases).

## Lizenz

Dieses Projekt steht unter der [MIT-Lizenz](LICENSE).
