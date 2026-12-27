import os
import sys
import unittest
from types import SimpleNamespace
from types import ModuleType
from unittest.mock import Mock, patch

from google.genai.errors import ServerError

from main import create_chat, run_chat


class FakeChat:
    def __init__(self):
        self.messages = []

    def send_message(self, message):
        self.messages.append(message)
        return SimpleNamespace(text="Here is the restaurant information.")


class ChatLoopTests(unittest.TestCase):
    def test_create_chat_registers_information_and_reservation_tools(self):
        fake_rag = ModuleType("rag")
        fake_rag.ask_restaurant = object()
        fake_tools = ModuleType("tools")
        fake_tools.check_availability = object()
        fake_tools.create_reservation = object()
        fake_tools.cancel_customer_reservation = object()

        with patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"}):
            with patch.dict(
                sys.modules, {"rag": fake_rag, "tools": fake_tools}
            ):
                with patch("main.genai.Client") as client_factory:
                    client, chat = create_chat()

        self.assertIs(client, client_factory.return_value)
        self.assertIs(chat, client_factory.return_value.chats.create.return_value)
        config = client_factory.return_value.chats.create.call_args.kwargs[
            "config"
        ]
        self.assertEqual(
            config["tools"],
            [
                fake_rag.ask_restaurant,
                fake_tools.check_availability,
                fake_tools.create_reservation,
                fake_tools.cancel_customer_reservation,
            ],
        )

    def test_main_keeps_client_open_during_chat_and_closes_it(self):
        client = SimpleNamespace(close=Mock())
        chat = FakeChat()

        with patch("main.create_chat", return_value=(client, chat)):
            with patch("main.run_chat") as run_chat_mock:
                from main import main

                main()

        run_chat_mock.assert_called_once_with(chat)
        client.close.assert_called_once_with()

    def test_sends_messages_until_user_exits(self):
        chat = FakeChat()
        user_inputs = ["", "What time do you open?", "exit"]

        with patch("builtins.input", side_effect=user_inputs):
            with patch("builtins.print"):
                run_chat(chat)

        self.assertEqual(chat.messages, ["What time do you open?"])

    def test_end_of_input_stops_chat(self):
        chat = FakeChat()

        with patch("builtins.input", side_effect=EOFError):
            with patch("builtins.print"):
                run_chat(chat)

        self.assertEqual(chat.messages, [])

    def test_503_is_reported_without_ending_the_chat(self):
        chat = FakeChat()
        chat.send_message = Mock(
            side_effect=[
                ServerError(
                    503,
                    {"error": {"message": "Busy", "status": "UNAVAILABLE"}},
                ),
                SimpleNamespace(text="The restaurant opens at 11 AM."),
            ]
        )

        with patch("builtins.input", side_effect=["hello", "What time?", "exit"]):
            with patch("builtins.print") as print_mock:
                run_chat(chat)

        self.assertEqual(chat.send_message.call_count, 2)
        self.assertTrue(
            any("(503)" in str(call) for call in print_mock.call_args_list)
        )


if __name__ == "__main__":
    unittest.main()
