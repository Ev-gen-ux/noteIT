from sqlalchemy import or_

from ..models import Note


def search_notes(query: str, user_id: int):
    if not query:
        return []
    like = f"%{query}%"
    return (
        Note.query.filter(Note.user_id == user_id)
        .filter(or_(Note.title.ilike(like), Note.content_md.ilike(like)))
        .order_by(Note.updated_at.desc())
        .all()
    )

