# Master Researching

Master Researching ist ein Agent Skill für weltweite Due Diligence mit öffentlichen Quellen. Er recherchiert Firmen und Privatpersonen und erstellt pro geprüfter Einheit ein fünfseitiges A4-PDF mit klickbaren Quellen.

- **Firmenprüfung** mit Registerprofil, Auszügen und amtlichen Veröffentlichungen, Beteiligungen, Organen und Zeichnungsrechten, Finanzangaben, Finanzierung, Verfahren, Sanktionen und Medienbefunden.
- **Personenprüfung** mit Identitätsabgleich, öffentlich belegten beruflichen Funktionen, Mandaten und Beteiligungen sowie für den Auftrag relevanten, öffentlich dokumentierten Vorgängen. Sie funktioniert auch ohne vorangehenden Firmenauftrag.
- **Vertiefung nach Firmenbericht** mit einer Frage zu den namentlich belegten Organen und weiteren relevanten Personen. Jede ausgewählte Person erhält einen eigenen Bericht.

Der Bericht nennt den Stichtag, die tatsächlich geprüften Länder und Quellen, wesentliche Beleggrenzen sowie den Stand offener Verfahren. Registerzugang und Tiefe hängen vom Land und den verfügbaren Quellen ab.

## Installation in Codex

Bitte den Skill Installer in Codex, das Verzeichnis [skills/master-researching](skills/master-researching/) aus diesem GitHub-Repository zu installieren. Gib ihm dazu die URL des Verzeichnisses.

Für eine manuelle Installation klone das Repository oder entpacke den GitHub-Download und kopiere den vollständigen Ordner `skills/master-researching` nach `.agents/skills/` im Projekt oder nach `~/.agents/skills/` für alle deine Projekte. Öffne danach eine neue Unterhaltung. Der Skill benötigt Webzugriff und eine Umgebung, die PDF-Dateien erzeugen und bereitstellen kann. Der mitgelieferte Renderer verwendet Python 3.10+. PyMuPDF ab 1.24 ist für Texte in weiteren Schriftsystemen verfügbar. Ohne PyMuPDF nutzt der Renderer für westeuropäische Texte automatisch die Python-Standardbibliothek. Der Skill erzeugt und verlinkt das fünfseitige PDF direkt bei jedem Prüfauftrag.

## Beispielaufträge

> Nutze $master-researching für die Beispiel AG in Zürich. Prüfe Firmenstruktur und Beteiligungen sowie die veröffentlichten Finanzierungsrunden der letzten fünf Jahre. Erstelle den Bericht als PDF.

> Nutze $master-researching für Alex Muster, ehemaliges Verwaltungsratsmitglied der Beispiel AG. Prüfe öffentliche Mandate und belegte Beteiligungen. Erstelle den Bericht als PDF.

Die Namen in den Beispielen sind Platzhalter.
