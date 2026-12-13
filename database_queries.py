"""Read-only database inspection helpers and a small CLI.

This module does not create tables or test files. It uses the application's
configured SQLAlchemy engine and session setup.
"""

import argparse

from database import SessionLocal
import models


def get_counts(db=None):
    """Return row counts for the three application tables."""
    own_session = db is None
    db = db or SessionLocal()
    try:
        return {
            "students": db.query(models.Student).count(),
            "complaints": db.query(models.Complaint).count(),
            "rants": db.query(models.Rant).count(),
        }
    finally:
        if own_session:
            db.close()


def list_students(limit=100, db=None):
    own_session = db is None
    db = db or SessionLocal()
    try:
        rows = db.query(models.Student).order_by(models.Student.id.desc()).limit(limit).all()
        return [
            {"id": r.id, "name": r.name, "roll_number": r.roll_number,
             "course": r.course, "semester": r.semester, "email": r.email}
            for r in rows
        ]
    finally:
        if own_session:
            db.close()


def list_complaints(limit=100, db=None):
    own_session = db is None
    db = db or SessionLocal()
    try:
        rows = db.query(models.Complaint).order_by(models.Complaint.id.desc()).limit(limit).all()
        return [
            {"id": r.id, "student_id": r.student_id,
             "student": r.student.name if r.student else None,
             "roll_number": r.student.roll_number if r.student else None,
             "category": r.category, "subject": r.subject,
             "description": r.description, "ai_subject": r.ai_subject,
             "priority": r.priority, "ai_email": r.ai_email,
             "created_at": r.created_at.isoformat() if r.created_at else None}
            for r in rows
        ]
    finally:
        if own_session:
            db.close()


def list_rants(limit=100, db=None):
    own_session = db is None
    db = db or SessionLocal()
    try:
        rows = db.query(models.Rant).order_by(models.Rant.id.desc()).limit(limit).all()
        return [
            {"id": r.id, "kind": r.kind, "content": r.content,
             "created_at": r.created_at.isoformat() if r.created_at else None}
            for r in rows
        ]
    finally:
        if own_session:
            db.close()


def print_table(title, rows):
    print(f"\n{title} ({len(rows)} rows)")
    if not rows:
        print("- No records")
        return
    for row in rows:
        print("- " + " | ".join(f"{key}: {value}" for key, value in row.items()))


def main():
    parser = argparse.ArgumentParser(description="Inspect Campus Care database records")
    parser.add_argument("--limit", type=int, default=100, help="Maximum records per table")
    parser.add_argument("--counts", action="store_true", help="Show only table row counts")
    parser.add_argument("--students", action="store_true", help="List students")
    parser.add_argument("--complaints", action="store_true", help="List complaints")
    parser.add_argument("--rants", action="store_true", help="List rant/confession posts")
    args = parser.parse_args()

    if args.counts:
        print("Table counts:", get_counts())
        return

    show_all = not (args.students or args.complaints or args.rants)
    if show_all or args.students:
        print_table("Students", list_students(args.limit))
    if show_all or args.complaints:
        print_table("Complaints", list_complaints(args.limit))
    if show_all or args.rants:
        print_table("Rants and confessions", list_rants(args.limit))


if __name__ == "__main__":
    main()
