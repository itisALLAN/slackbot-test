"""Slack Slash Command Handler Module.

This module provides a basic framework for handling Slack slash commands and
can be extended to support interactive components, attachments, callbacks, and
more complex Slack bot interactions.

Example:
    Basic usage in a Flask application::

        from slashCommand import Slash

        # Create a slash command handler
        commander = Slash("Hello from Slackbot!")

        # Get the message to send
        response_text = commander.getMessage()

Note:
    This is starter code designed to be extended. Consider adding:
    - Button and menu attachments
    - Callback handling for interactive components
    - Command parsing and routing
    - User-specific responses
    - Error handling and validation
"""


class Slash:
    """Handler for Slack slash commands with extensible architecture.

    This class provides a simple interface for managing responses to Slack slash
    commands. It serves as a foundation that can be extended to handle more
    complex interactions like buttons, menus, dialogs, and callbacks.

    The class currently stores a single message response, but can be expanded to:
    - Parse command arguments and parameters
    - Route different commands to different handlers
    - Build rich message attachments with buttons and menus
    - Handle interactive component callbacks
    - Manage conversation state
    - Integrate with databases or external APIs

    Attributes:
        msg (str): The message text to be returned as a response to the slash
            command. This will be displayed in the Slack channel where the
            command was invoked.

    Example:
        Basic instantiation and usage::

            # Create a handler with a simple message
            slash_handler = Slash("Command received!")

            # Get the message for Slack API
            response = slash_handler.getMessage()
            # Returns: "Command received!"

        Extended usage in a Flask route::

            @app.route("/slack/command", methods=["POST"])
            def handle_command():
                command_info = request.form

                # Create handler with dynamic message
                handler = Slash(f"Hello, <@{command_info['user_id']}>!")

                # Send response via Slack API
                slack_client.chat_postMessage(
                    channel=command_info["channel_name"],
                    text=handler.getMessage()
                )
                return make_response("", 200)

    Extensibility Examples:
        Adding command parsing::

            class Slash:
                def __init__(self, message, command_text=""):
                    self.msg = message
                    self.command = command_text

                def parse_command(self):
                    # Parse command_text for arguments
                    parts = self.command.split()
                    return parts

        Adding interactive buttons::

            def get_message_with_buttons(self):
                return {
                    "text": self.msg,
                    "attachments": [{
                        "text": "Choose an action:",
                        "callback_id": "action_selection",
                        "actions": [
                            {"name": "action", "text": "Approve",
                             "type": "button", "value": "approve"},
                            {"name": "action", "text": "Deny",
                             "type": "button", "value": "deny"}
                        ]
                    }]
                }
    """

    def __init__(self, message):
        """Initialize the Slash command handler.

        Args:
            message (str): The text message to return as a response to the
                slash command. This should be a string that will be displayed
                in the Slack channel. Supports Slack's mrkdwn formatting.

        Example:
            >>> handler = Slash("Welcome to the bot!")
            >>> handler.msg
            'Welcome to the bot!'

            >>> # With Slack formatting
            >>> handler = Slash("*Bold text* and _italic text_")
            >>> handler.getMessage()
            '*Bold text* and _italic text_'
        """
        self.msg = message

    def getMessage(self):
        """Retrieve the stored message for the slash command response.

        Returns:
            str: The message text that was set during initialization. This
                message will be posted to the Slack channel where the slash
                command was invoked.

        Example:
            >>> handler = Slash("Operation completed successfully!")
            >>> handler.getMessage()
            'Operation completed successfully!'

            >>> # Typical usage in a Slack bot
            >>> response_text = handler.getMessage()
            >>> slack_client.chat_postMessage(
            ...     channel="#general",
            ...     text=response_text
            ... )

        Note:
            In future extensions, this method could be modified to return
            more complex response objects including attachments, blocks,
            or interactive components.
        """
        return self.msg
