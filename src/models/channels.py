from db import db


class Channel(db.Model):
    __tablename__ = 'channels'

    channel_id = db.Column(db.Integer, primary_key=True)
    channel_name = db.Column(db.String(255), unique=True, nullable=False)
    is_private = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())

    members = db.relationship('ChannelMember', back_populates='channel', cascade='all, delete-orphan')
    invitations = db.relationship('ChannelInvitation', back_populates='channel', cascade='all, delete-orphan')

    @classmethod
    def find_by_name(cls, name):
        return cls.query.filter_by(channel_name=name).first()

    @classmethod
    def list_all_public(cls):
        return cls.query.filter_by(is_private=False).all()




