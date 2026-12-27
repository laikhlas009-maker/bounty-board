import argparse
import sys

from .gallery import GalleryManager
from .renderer import GalleryRenderer

def main():
    parser = argparse.ArgumentParser(description="Playground Gallery Manager")
    subparsers = parser.add_subparsers(dest="command")

    add_parser = subparsers.add_parser("add", help="Add a new item")
    add_parser.add_argument("--title", required=True)
    add_parser.add_argument("--code", required=True)
    add_parser.add_argument("--output", required=True)
    add_parser.add_argument("--author", default="anonymous")

    list_parser = subparsers.add_parser("list", help="List all items")
    list_parser.add_argument("--format", choices=["html", "markdown"], default="markdown")

    delete_parser = subparsers.add_parser("delete", help="Delete an item")
    delete_parser.add_argument("--id", required=True)

    args = parser.parse_args()

    manager = GalleryManager()

    if args.command == "add":
        item_id = manager.add_item(args.title, args.code, args.output, args.author)
        print(f"Added item: {item_id}")
    elif args.command == "list":
        items = manager.list_items()
        renderer = GalleryRenderer()
        if args.format == "html":
            print(renderer.render_html(items))
        else:
            print(renderer.render_markdown(items))
    elif args.command == "delete":
        if manager.delete_item(args.id):
            print(f"Deleted item: {args.id}")
        else:
            print(f"Item not found: {args.id}")
            sys.exit(1)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()