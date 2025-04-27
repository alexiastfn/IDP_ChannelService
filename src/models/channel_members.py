from db import db
class ChannelMember(db.Model):
    __tablename__ = 'channel_members'

    channel_id = db.Column(db.Integer, db.ForeignKey('channels.channel_id', ondelete="CASCADE"), primary_key=True)
    username = db.Column(db.String(255), primary_key=True)
    is_admin = db.Column(db.Boolean, nullable=False, default=False)
    joined_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())

    channel = db.relationship('Channel', back_populates='members')

    @classmethod
    def find_member(cls, channel_id, username):
        return cls.query.filter_by(channel_id=channel_id, username=username).first()

    @classmethod
    def find_channels_for_user(cls, username):
        return db.session.query(Channel).join(cls).filter(cls.username == username).all()