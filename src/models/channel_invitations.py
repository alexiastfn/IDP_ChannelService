from db import db
class ChannelInvitation(db.Model):
    __tablename__ = 'channel_invitations'

    invitation_id = db.Column(db.Integer, primary_key=True)
    channel_id = db.Column(db.Integer, db.ForeignKey('channels.channel_id', ondelete="CASCADE"), nullable=False)
    username = db.Column(db.String(255), nullable=False)
    invited_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())
    accepted = db.Column(db.Boolean, default=False)

    channel = db.relationship('Channel', back_populates='invitations')

    @classmethod
    def find_invitation(cls, channel_id, username):
        return cls.query.filter_by(channel_id=channel_id, username=username).first()

    @classmethod
    def find_invitations_for_user(cls, username):
        return cls.query.filter_by(username=username).all()