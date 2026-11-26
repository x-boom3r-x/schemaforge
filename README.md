# schemaforge

A small tool that reads a SQLite database and writes its documentation, and that compares two schemas to show what changed.

I built it during my databases course. We worked a lot on PL/SQL and on triggers, and I wanted a tool that could show a schema in a clean way and also help me see the difference between two versions of a database.

---

## Part 1 - English

### What it does

`schemaforge` has two commands.

- `docs` reads a SQLite database and writes a Markdown file with the tables, the columns, the foreign keys, the indexes, the triggers and a Mermaid diagram.
- `diff` reads two SQLite databases and prints the tables and columns that were added or removed, followed by the SQL to apply the changes.

### Why I made it

In the database course we had to write triggers and procedures, and I often lost track of which table had which column. I also had an old and a new version of the same database and I wanted to see the difference without opening a GUI. So I wrote this.

I started with SQLite because it is already in Python, so I did not need to install a server. I would like to add PostgreSQL later.

### How to run it

Only Python 3.9 or newer is needed.

```bash
python demo/make_demo.py
python main.py docs --db demo/demo_v1.db --out docs/demo_schema.md
python main.py diff --old demo/demo_v1.db --new demo/demo_v2.db
```

### Example

```text
Added tables:   products
Removed tables: -
Added columns:  users.email
Removed columns: -

CREATE TABLE products (id INTEGER PRIMARY KEY, title TEXT NOT NULL, price REAL);
ALTER TABLE "users" ADD COLUMN "email" TEXT;
```

The `docs` command also produces a Markdown file with a Mermaid `erDiagram`, so the diagram appears directly on GitHub.

### How it works

1. I open the database with the `sqlite3` module.
2. I read the tables from `sqlite_master`.
3. For each table I use `PRAGMA table_info`, `PRAGMA foreign_key_list`, `PRAGMA index_list` and `PRAGMA index_info`.
4. I render everything into Markdown.
5. For the diff, I compare the two schemas in Python and I generate the `CREATE TABLE` and `ALTER TABLE ... ADD COLUMN` statements.

### What it does not do

- It only supports SQLite for now.
- The diff does not handle renamed columns or changed types automatically, it prints a TODO comment for the removed ones.
- It does not run the migration, it only prints the SQL.
- It does not read views or stored procedures (SQLite does not really have procedures anyway).

### Tests

```bash
python -m unittest discover -s tests
```

Four tests: introspect tables and columns, render the Markdown, detect an added column, detect an added table.

### What I want to add later

- a PostgreSQL connection
- a real HTML page with the diagram
- a `--check` option that returns a non-zero exit code when the schema changed

---

## Part 2 - Français

### Ce que ça fait

`schemaforge` a deux commandes.

- `docs` lit une base SQLite et écrit un fichier Markdown avec les tables, les colonnes, les clés étrangères, les index, les triggers et un diagramme Mermaid.
- `diff` lit deux bases SQLite et affiche les tables et les colonnes ajoutées ou supprimées, puis le SQL pour appliquer les changements.

### Pourquoi je l'ai fait

En cours de base de données on a beaucoup écrit de triggers et de procédures, et je perdais souvent le fil de quelle table avait quelle colonne. J'avais aussi une ancienne et une nouvelle version de la même base et je voulais voir la différence sans ouvrir un logiciel graphique. Donc j'ai écrit cet outil.

J'ai commencé avec SQLite parce qu'il est déjà dans Python, donc je n'avais pas besoin d'installer un serveur. J'aimerais ajouter PostgreSQL plus tard.

### Comment le lancer

Il faut seulement Python 3.9 ou plus.

```bash
python demo/make_demo.py
python main.py docs --db demo/demo_v1.db --out docs/demo_schema.md
python main.py diff --old demo/demo_v1.db --new demo/demo_v2.db
```

### Exemple

```text
Added tables:   products
Removed tables: -
Added columns:  users.email
Removed columns: -

CREATE TABLE products (id INTEGER PRIMARY KEY, title TEXT NOT NULL, price REAL);
ALTER TABLE "users" ADD COLUMN "email" TEXT;
```

La commande `docs` produit aussi un fichier Markdown avec un `erDiagram` Mermaid, donc le diagramme s'affiche directement sur GitHub.

### Comment ça marche

1. J'ouvre la base avec le module `sqlite3`.
2. Je lis les tables dans `sqlite_master`.
3. Pour chaque table j'utilise `PRAGMA table_info`, `PRAGMA foreign_key_list`, `PRAGMA index_list` et `PRAGMA index_info`.
4. Je génère le Markdown.
5. Pour le diff, je compare les deux schémas en Python et je génère les instructions `CREATE TABLE` et `ALTER TABLE ... ADD COLUMN`.

### Ce que ça ne fait pas

- Il ne supporte que SQLite pour le moment.
- Le diff ne gère pas les colonnes renommées ni les types changés automatiquement, il affiche un commentaire TODO pour les colonnes supprimées.
- Il n'exécute pas la migration, il affiche seulement le SQL.
- Il ne lit pas les vues ni les procédures stockées (SQLite n'a pas vraiment de procédures de toute façon).

### Tests

```bash
python -m unittest discover -s tests
```

Quatre tests : introspecter les tables et les colonnes, générer le Markdown, détecter une colonne ajoutée, détecter une table ajoutée.

### Ce que je veux ajouter plus tard

- une connexion PostgreSQL
- une vraie page HTML avec le diagramme
- une option `--check` qui renvoie un code de sortie non nul quand le schéma a changé
