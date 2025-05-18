from flask import Blueprint, request, jsonify, current_app
import jwt

from models.channel_invitations import ChannelInvitation
from models.channel_members import ChannelMember
from services.channel_service import ChannelService
from config import Configuration

channels_bp = Blueprint('channels', __name__)
channel_service = ChannelService()

def extract_username_from_token():
    auth_header = request.headers.get('Authorization', '')
    if not auth_header.startswith('Bearer '):
        current_app.logger.error("Missing or invalid Authorization header")
        print("ERROR: Missing or invalid Authorization header")
        return None, "Missing or invalid Authorization header"

    token = auth_header.split(" ")[1]

    try:
        payload = jwt.decode(token, Configuration.JWT_SECRET_KEY, algorithms=["HS256"])
        username = payload.get("sub")
        current_app.logger.info("INFO Token 'sub' extracted")

        if not username:
            print("ERROR: Token missing 'sub' claim")
            current_app.logger.error("Token missing 'sub' claim")
            return None, "Token missing 'sub' claim"

        current_app.logger.debug(f"Token decoded successfully, username: {username}")
        print(f"DEBUG: Token decoded successfully, username: {username}")
        return username, None
    except jwt.ExpiredSignatureError:
        current_app.logger.error("Token has expired")
        print("ERROR: Token has expired")
        return None, "Token has expired"
    except jwt.InvalidTokenError:
        current_app.logger.error("Invalid token")
        print("ERROR: Invalid token")
        return None, "Invalid token"


@channels_bp.route('/create', methods=['POST'])
def create_channel():
    print("INFO: Creating channel...")
    username, error = extract_username_from_token()
    if error:
        print(f"ERROR: {error}")
        current_app.logger.error(f"Authentication error: {error}")
        return jsonify({"msg": error}), 401

    data = request.get_json()
    channel_name = data.get('channel_name')
    is_private = data.get('is_private', False)

    if not channel_name:
        print("ERROR: Channel name is required")
        current_app.logger.error("Channel name is required")
        return jsonify({"msg": "Channel name is required"}), 400

    print(f"INFO: Creating channel with name: {channel_name}, private: {is_private}")
    current_app.logger.info(f"Creating channel with name: {channel_name}, private: {is_private}")

    channel = channel_service.create_channel(channel_name, is_private)
    if channel:
        print(f"INFO: Channel created successfully, channel_id: {channel.channel_id}")
        current_app.logger.info(f"INFO: Channel created successfully, channel_id: {channel.channel_id}")

        member = channel_service.add_member_to_channel(channel.channel_id, username, is_admin=True)
        if member:
            print(f"INFO: User {username} added to channel {channel.channel_id} as admin")
            current_app.logger.info(f"INFO: User {username} added to channel {channel.channel_id} as admin")
            return jsonify({"msg": "Channel created successfully", "channel_id": channel.channel_id}), 201

        print(f"ERROR: Failed to add user {username} as admin to the channel")
        current_app.logger.error(f"ERROR: Failed to add user {username} as admin to the channel")
        return jsonify({"msg": "Channel creation failed, user not added to channel"}), 400

    print("ERROR: Channel creation failed")
    current_app.logger.error("ERROR: Channel creation failed")
    return jsonify({"msg": "Channel creation failed"}), 400


@channels_bp.route('/public', methods=['GET'])
def list_public_channels():
    print("INFO: Listing public channels...")
    current_app.logger.info("INFO: Listing public channels...")
    channels = channel_service.list_public_channels()

    print(f"INFO: Found {len(channels)} public channels")
    current_app.logger.info(f"INFO: Found {len(channels)} public channels")
    return jsonify([{"channel_id": c.channel_id, "channel_name": c.channel_name} for c in channels]), 200


@channels_bp.route('/<int:channel_id>/add_member', methods=['POST'])
def add_member(channel_id):
    print(f"INFO: Adding member to channel {channel_id}...")
    username, error = extract_username_from_token()
    if error:
        print(f"ERROR: {error}")
        current_app.logger.error(f"ERROR: {error}")
        return jsonify({"msg": error}), 401

    data = request.get_json()
    member_username = data.get('username')
    is_admin = data.get('is_admin', False)

    if not member_username:
        print("ERROR: Username is required")
        current_app.logger.error("ERROR: Username is required")
        return jsonify({"msg": "Username is required"}), 400
    
    if not channel_service.check_user_exists(member_username):
        print(f"ERROR: User {member_username} does not exist")
        current_app.logger.error(f"ERROR: User {member_username} does not exist")
        return jsonify({"msg": "User does not exist"}), 400

    print(f"INFO: Adding {member_username} as member (Admin: {is_admin})")
    current_app.logger.info(f"INFO: Adding {member_username} as member (Admin: {is_admin})")
    member = channel_service.add_member_to_channel(channel_id, member_username, is_admin)
    if member:
        print(f"INFO: User {member_username} added to channel {channel_id} successfully")
        current_app.logger.info(f"INFO: User {member_username} added to channel {channel_id} successfully")
        return jsonify({"msg": f"User {member_username} added to channel {channel_id} successfully"}), 201

    print(f"ERROR: Failed to add user {member_username} to channel {channel_id}")
    current_app.logger.error(f"ERROR: Failed to add user {member_username} to channel {channel_id}")
    return jsonify({"msg": "Failed to add user to channel"}), 400


@channels_bp.route('/<int:channel_id>/invite', methods=['POST'])
def send_invitation(channel_id):
    print(f"INFO: Sending invitation for channel {channel_id}...")
    current_app.logger.info(f"INFO: Sending invitation for channel {channel_id}...")

    username, error = extract_username_from_token()
    if error:
        print(f"ERROR: {error}")
        current_app.logger.error(f"ERROR: {error}")
        return jsonify({"msg": error}), 401

    data = request.get_json()
    invited_username = data.get('username')

    if not invited_username:
        print("ERROR: Username is required")
        current_app.logger.error("ERROR: Username is required")
        return jsonify({"msg": "Username is required"}), 400
    
    if not channel_service.check_user_exists(invited_username):
        print(f"ERROR: User {invited_username} does not exist")
        current_app.logger.error(f"ERROR: User {invited_username} does not exist")
        return jsonify({"msg": "User does not exist"}), 400

    user_member = ChannelMember.query.filter_by(channel_id=channel_id, username=username).first()

    if not user_member:
        print(f"ERROR: User {username} is not a member of the channel")
        current_app.logger.error(f"ERROR: User {username} is not a member of the channel")
        return jsonify({"msg": "You are not a member of this channel"}), 403

    if not user_member.is_admin:
        print(f"ERROR: User {username} is not an admin of the channel")
        current_app.logger.error(f"ERROR: User {username} is not an admin of the channel")
        return jsonify({"msg": "Only admins can send invitations"}), 403

    invited_member = ChannelMember.query.filter_by(channel_id=channel_id, username=invited_username).first()
    if invited_member:
        print(f"ERROR: User {invited_username} is already a member of channel {channel_id}")
        current_app.logger.error(f"ERROR: User {invited_username} is already a member of channel {channel_id}")
        return jsonify({"msg": f"User {invited_username} is already a member of this channel"}), 400

    existing_invitation = ChannelInvitation.query.filter_by(channel_id=channel_id, username=invited_username).first()
    if existing_invitation:
        print(f"ERROR: Invitation already sent to {invited_username} for channel {channel_id}")
        current_app.logger.error(f"ERROR: Invitation already sent to {invited_username} for channel {channel_id}")
        return jsonify({"msg": f"Invitation already sent to {invited_username} for this channel"}), 400

    print(f"INFO: Sending invitation to {invited_username}")
    current_app.logger.info(f"INFO: Sending invitation to {invited_username}")
    invitation = channel_service.send_invitation(channel_id, invited_username)
    if invitation:
        print(f"INFO: Invitation sent to {invited_username} for channel {channel_id}")
        current_app.logger.info(f"INFO: Invitation sent to {invited_username} for channel {channel_id}")
        return jsonify({"msg": f"Invitation sent to {invited_username} for channel {channel_id}"}), 201

    print(f"ERROR: Failed to send invitation to {invited_username} for channel {channel_id}")
    current_app.logger.error(f"ERROR: Failed to send invitation to {invited_username} for channel {channel_id}")
    return jsonify({"msg": "Failed to send invitation"}), 400



@channels_bp.route('/invitations', methods=['GET'])
def get_invitations():
    print("INFO: Retrieving invitations...")
    current_app.logger.info("INFO: Retrieving invitations...")

    username, error = extract_username_from_token()
    if error:
        print(f"ERROR: {error}")
        return jsonify({"msg": error}), 401

    invitations = channel_service.get_invitations_for_user(username)
    print(f"INFO: Found {len(invitations)} invitations for user {username}")
    current_app.logger.info(f"INFO: Found {len(invitations)} invitations for user {username}")

    return jsonify([{
        "invitation_id": i.invitation_id,
        "channel_id": i.channel_id,
        "channel_name": i.channel.channel_name,
        "invited_at": i.invited_at,
        "accepted": i.accepted
    } for i in invitations]), 200


@channels_bp.route('/accept_invitation/<int:invitation_id>', methods=['POST'])
def accept_invitation(invitation_id):
    print(f"INFO: Accepting invitation {invitation_id}...")
    current_app.logger.info(f"INFO: Accepting invitation {invitation_id}...")

    username, error = extract_username_from_token()
    if error:
        print(f"ERROR: {error}")
        current_app.logger.error(f"ERROR: {error}")
        return jsonify({"msg": error}), 401

    invitation = channel_service.accept_invitation(invitation_id)
    if invitation:
        print(f"INFO: Invitation {invitation_id} accepted successfully")
        current_app.logger.info(f"INFO: Invitation {invitation_id} accepted successfully")
        return jsonify({"msg": f"Invitation {invitation_id} accepted successfully"}), 200

    print(f"ERROR: Failed to accept invitation {invitation_id}")
    current_app.logger.info(f"ERROR: Failed to accept invitation {invitation_id}")
    return jsonify({"msg": "Failed to accept invitation"}), 400

@channels_bp.route('/info/<string:channel_name>', methods=['GET'])
def get_channel_info(channel_name):
    username, error = extract_username_from_token()
    if error:
        current_app.logger.error(f"ERROR: {error}")
        return jsonify({"msg": error}), 401

    channel_info, error = channel_service.get_channel_info(channel_name, username)

    if error:
        current_app.logger.error(f"ERROR: {error}")
        return jsonify({"msg": error}), 400

    current_app.logger.info(f"INFO: channel_info: {channel_info}")
    return jsonify(channel_info), 200
