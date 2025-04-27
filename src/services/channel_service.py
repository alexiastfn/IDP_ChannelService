from models.channel_invitations import ChannelInvitation
from models.channel_members import ChannelMember
from models.channels import Channel
from db import db
import requests

class ChannelService:
    def check_user_exists(self, username):
        try:
            response = requests.post("http://userservice:5000/user_exists", json={"username": username})
            if response.status_code == 200:
                return response.json().get("exists", False)
            return False
        except requests.RequestException as e:
            print(f"ERROR: Failed to check user existence: {e}")
            return False

    def create_channel(self, channel_name, is_private=False):
        channel = Channel(channel_name=channel_name, is_private=is_private)
        try:
            db.session.add(channel)
            db.session.commit()
            return channel
        except Exception as e:
            db.session.rollback()
            return None

    def list_public_channels(self):
        return Channel.list_all_public()

    def add_member_to_channel(self, channel_id, username, is_admin=False):
        member = ChannelMember(channel_id=channel_id, username=username, is_admin=is_admin)
        try:
            db.session.add(member)
            db.session.commit()
            return member
        except Exception as e:
            db.session.rollback()
            return None

    def send_invitation(self, channel_id, username):
        invitation = ChannelInvitation(channel_id=channel_id, username=username)
        try:
            db.session.add(invitation)
            db.session.commit()
            return invitation
        except Exception as e:
            db.session.rollback()
            return None

    def get_invitations_for_user(self, username):
        return ChannelInvitation.find_invitations_for_user(username)

    def accept_invitation(self, invitation_id):
        invitation = ChannelInvitation.query.get(invitation_id)
        if not invitation:
            return None

        if invitation.accepted:
            print(f"INFO: Invitation {invitation_id} was already accepted")
            return None

        invitation.accepted = True
        try:
            db.session.add(invitation)
            db.session.commit()
            return invitation
        except Exception as e:
            print(f"ERROR: Failed to accept invitation {invitation_id}: {str(e)}")
            db.session.rollback()
            return None

    def get_channel_info(self, channel_name, username):
        # Căutăm canalul după nume
        channel = Channel.query.filter_by(channel_name=channel_name).first()
        if not channel:
            return None, "Channel not found"

        # Obținem membrii canalului
        members = ChannelMember.query.filter_by(channel_id=channel.channel_id).all()

        # Verificăm dacă utilizatorul este membru al canalului
        user_member = ChannelMember.query.filter_by(channel_id=channel.channel_id, username=username).first()

        # Dacă canalul este privat și utilizatorul nu este membru, returnăm un mesaj de eroare
        if channel.is_private and not user_member:
            return {
                "channel_id": channel.channel_id,
                "channel_name": channel.channel_name,
                "members": []
            }, "User not a member of private channel"

        # Dacă canalul este public, toți membrii sunt vizibili
        if channel.is_private:
            members_list = [{"username": m.username} for m in members if m.channel_id == channel.channel_id]
        else:
            members_list = [{"username": m.username} for m in members]

        # Dacă utilizatorul este admin, adăugăm și invitațiile
        invitations = []
        if user_member and user_member.is_admin:
            invitations = [{
                "invitation_id": i.invitation_id,
                "username": i.username,
                "invited_at": i.invited_at,
                "accepted": i.accepted
            } for i in ChannelInvitation.query.filter_by(channel_id=channel.channel_id).all()]

        return {
            "channel_id": channel.channel_id,
            "channel_name": channel.channel_name,
            "members": members_list,
            "invitations": invitations
        }, None

