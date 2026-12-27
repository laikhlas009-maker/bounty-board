# Playground Gallery

A system to manage and display code examples in the lateralus-lang playground.

## Architecture

- `GalleryManager`: Handles CRUD operations and persistence.
- `GalleryRenderer`: Converts gallery items to HTML or Markdown.
- `CLI`: Command-line interface for managing the gallery.

## Usage

### Adding an Item

```bash
python -m src.playground_gallery.cli add --title "My Example" --code "print('hello')" --output "hello" --author "john"
```

### Listing Items

```bash
python -m src.playground_gallery.cli list --format markdown
```

### Deleting an Item

```bash
python -m src.playground_gallery.cli delete --id item_1234567890
```

## Data Model

Each gallery item contains:
- `id`: Unique identifier
- `title`: Display title
- `code`: The code snippet
- `output`: The execution output
- `created_at`: Timestamp
- `author`: Author name

## Testing

Run tests with:

```bash
python -m unittest discover tests
```