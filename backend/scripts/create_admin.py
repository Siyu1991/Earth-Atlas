from __future__ import annotations

import argparse
from getpass import getpass

from app.core.security import hash_password
from app.database import SessionLocal
from app.models.user import User


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create or promote an Earth Atlas administrator"
    )
    parser.add_argument("--email", required=True)
    parser.add_argument("--username")
    parser.add_argument("--display-name")
    parser.add_argument(
        "--reset-password",
        action="store_true",
        help="Prompt for and replace the password of an existing account",
    )
    return parser.parse_args()


def prompted_password() -> str:
    password = getpass("Admin password: ")
    confirmation = getpass("Confirm password: ")
    if password != confirmation:
        raise ValueError("Passwords do not match")
    if len(password) < 6:
        raise ValueError("Password must contain at least 6 characters")
    return password


def main() -> int:
    args = parse_args()
    email = args.email.strip().casefold()
    if "@" not in email:
        print("A valid email address is required")
        return 2
    with SessionLocal() as db:
        user = db.query(User).filter(User.email == email).first()
        if user is None:
            username = str(args.username or "").strip()
            if not username:
                print("--username is required when creating a new account")
                return 2
            if db.query(User).filter(User.username == username).first():
                print("Username already exists")
                return 2
            try:
                password = prompted_password()
            except ValueError as exc:
                print(str(exc))
                return 2
            user = User(
                email=email,
                username=username,
                display_name=args.display_name or username,
                password_hash=hash_password(password),
                auth_provider="email",
                is_active=True,
                is_admin=True,
            )
            db.add(user)
            action = "created"
        else:
            if args.reset_password or not user.password_hash:
                try:
                    user.password_hash = hash_password(prompted_password())
                except ValueError as exc:
                    print(str(exc))
                    return 2
            user.is_active = True
            user.is_admin = True
            if args.display_name:
                user.display_name = args.display_name
            action = "promoted"
        db.commit()
    print(f"administrator_{action} email={email}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
