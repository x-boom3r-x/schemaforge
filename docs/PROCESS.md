# How I built schemaforge

This is the process, in English first and then in French.

---

## Part 1 - English

### 1. The idea

I wanted a tool for my database course. We spent a lot of time on PL/SQL and triggers, and I noticed that I was always opening the database to remember the columns. I decided to write a small tool that reads the schema and writes a Markdown file.

At the same time I had two versions of a database (an old one and a new one) and I wanted to see what changed. So I added a `diff` command.

### 2. Choosing SQLite

My first idea was PostgreSQL, but it needs a server and a driver (`psycopg`). To keep the project simple and easy to test, I used SQLite, which is already in the Python standard library.

This was a good decision for a first version: I can create a database in a few lines and the tests run without any external service.

### 3. Reading the schema

I read the table list from `sqlite_master`:

```sql
SELECT name, sql FROM sqlite_master
WHERE type = 'table' AND name NOT LIKE 'sqlite_%';
```

For each table I used the `PRAGMA` commands. `PRAGMA table_info` gives the columns with the type, the null constraint, the default value and the primary key. `PRAGMA foreign_key_list` gives the foreign keys. `PRAGMA index_list` and `PRAGMA index_info` give the indexes.

One problem: `PRAGMA table_info(table)` does not accept a parameter. I had to put the table name directly in the query, so I wrote a small `quote` function to escape the double quotes and avoid breaking the SQL.

### 4. The Mermaid diagram

I wanted the diagram to appear on GitHub. GitHub renders Mermaid in Markdown, so I generate an `erDiagram` block. Each table becomes a block with its columns, and each foreign key becomes a relation like this:

```text
users ||--o{ orders : "user_id"
```

I had to replace special characters in the table and column names because Mermaid does not like some characters. The `safe` function replaces everything that is not a letter, a number or an underscore.

### 5. The diff

The diff is simple Python. I compare the table names and the column names of the two schemas. For an added table I use the original `CREATE TABLE` statement that SQLite stores in `sqlite_master`. For an added column I build an `ALTER TABLE ... ADD COLUMN` statement.

For a removed table or column I do not generate a destructive SQL automatically. I print a TODO comment, because I think it is dangerous to drop something without a human check.

### 6. Tests

I wrote four tests with `unittest`. Each test creates a temporary SQLite database, runs a few `CREATE TABLE`, and checks the result.

The tests are:

- introspect the tables and the columns;
- render the Markdown and check the table name;
- detect an added column;
- detect an added table.

### 7. Problems

The main problem was the `PRAGMA` syntax with the table name. The second problem was the Mermaid syntax: a column name with a dash or a space breaks the diagram, so I had to sanitize the names.

I also had to decide what to do with the removed columns. I chose to print a TODO and not to drop anything automatically.

### 8. Time

It took me about two evenings, maybe 5 hours. The introspection was fast. The diff and the Mermaid rendering took a bit more time.

### 9. What I would do next

I would add PostgreSQL. The code is already separated between `introspect`, `render` and `diff`, so I would add a `postgres.py` module with the same functions. I would also add an HTML output with the diagram, and a `--check` mode for CI.

---

## Part 2 - Français

### 1. L'idée

Je voulais un outil pour mon cours de base de données. On a passé beaucoup de temps sur PL/SQL et les triggers, et je remarquais que j'ouvrais toujours la base pour me rappeler les colonnes. J'ai décidé d'écrire un petit outil qui lit le schéma et écrit un fichier Markdown.

En même temps j'avais deux versions d'une base (une ancienne et une nouvelle) et je voulais voir ce qui avait changé. J'ai donc ajouté une commande `diff`.

### 2. Le choix de SQLite

Ma première idée était PostgreSQL, mais il faut un serveur et un pilote (`psycopg`). Pour garder le projet simple et facile à tester, j'ai utilisé SQLite, qui est déjà dans la bibliothèque standard de Python.

C'était une bonne décision pour une première version : je peux créer une base en quelques lignes et les tests tournent sans service externe.

### 3. Lire le schéma

Je lis la liste des tables dans `sqlite_master` :

```sql
SELECT name, sql FROM sqlite_master
WHERE type = 'table' AND name NOT LIKE 'sqlite_%';
```

Pour chaque table j'utilise les commandes `PRAGMA`. `PRAGMA table_info` donne les colonnes avec le type, la contrainte de nullité, la valeur par défaut et la clé primaire. `PRAGMA foreign_key_list` donne les clés étrangères. `PRAGMA index_list` et `PRAGMA index_info` donnent les index.

Un problème : `PRAGMA table_info(table)` n'accepte pas de paramètre. J'ai dû mettre le nom de la table directement dans la requête, donc j'ai écrit une petite fonction `quote` pour échapper les guillemets et ne pas casser le SQL.

### 4. Le diagramme Mermaid

Je voulais que le diagramme s'affiche sur GitHub. GitHub affiche Mermaid dans le Markdown, donc je génère un bloc `erDiagram`. Chaque table devient un bloc avec ses colonnes, et chaque clé étrangère devient une relation comme ceci :

```text
users ||--o{ orders : "user_id"
```

J'ai dû remplacer les caractères spéciaux dans les noms de tables et de colonnes parce que Mermaid n'aime pas certains caractères. La fonction `safe` remplace tout ce qui n'est pas une lettre, un chiffre ou un underscore.

### 5. Le diff

Le diff est du Python simple. Je compare les noms de tables et les noms de colonnes des deux schémas. Pour une table ajoutée j'utilise le `CREATE TABLE` d'origine que SQLite stocke dans `sqlite_master`. Pour une colonne ajoutée je construis un `ALTER TABLE ... ADD COLUMN`.

Pour une table ou une colonne supprimée je ne génère pas de SQL destructif automatiquement. J'affiche un commentaire TODO, parce que je trouve dangereux de supprimer quelque chose sans vérification humaine.

### 6. Les tests

J'ai écrit quatre tests avec `unittest`. Chaque test crée une base SQLite temporaire, exécute quelques `CREATE TABLE` et vérifie le résultat.

Les tests sont :

- introspecter les tables et les colonnes ;
- générer le Markdown et vérifier le nom de la table ;
- détecter une colonne ajoutée ;
- détecter une table ajoutée.

### 7. Les problèmes

Le problème principal était la syntaxe `PRAGMA` avec le nom de la table. Le deuxième problème était la syntaxe Mermaid : un nom de colonne avec un tiret ou un espace casse le diagramme, donc j'ai dû nettoyer les noms.

J'ai aussi dû décider quoi faire des colonnes supprimées. J'ai choisi d'afficher un TODO et de ne rien supprimer automatiquement.

### 8. Le temps

Ça m'a pris environ deux soirées, peut-être 5 heures. L'introspection a été rapide. Le diff et le rendu Mermaid ont pris un peu plus de temps.

### 9. Ce que je ferais ensuite

J'ajouterais PostgreSQL. Le code est déjà séparé entre `introspect`, `render` et `diff`, donc j'ajouterais un module `postgres.py` avec les mêmes fonctions. J'ajouterais aussi une sortie HTML avec le diagramme, et un mode `--check` pour la CI.
