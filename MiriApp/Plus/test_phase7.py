"""No network, private chats, or real microphone required."""

import json
import unittest
from unittest.mock import patch

import adil
import adil_dialogue
import cloud
import social_cues
from phase7.probes import QUESTIONS


class SocialTurns(unittest.TestCase):
    def test_shift(self):
        history = []
        for text, kind in zip(QUESTIONS, ["cheer", "play", "loss", "mixed", "clarify", ""], strict=True):
            self.assertEqual(adil_dialogue.social_turn(text, history), kind)
            history.extend(
                [{"role": "user", "content": text}, {"role": "assistant", "content": "Congratulations!"}]
            )

    def test_not_a_party(self):
        for text in [
            "I thought I won the race.",
            "I won but I feel empty. No advice.",
            "I never won a prize.",
            "I finally passed out and got hurt.",
            "I finally got in but I'm nervous.",
            "I wish I won.",
            "Don't celebrate with me.",
            "We finished a draft. Explain the ending.",
            "I got fired. Please celebrate with me.",
            "I finally won! My aunt died yesterday.",
            "Help me text Sam to celebrate with me.",
            "Stop joking. Play along.",
        ]:
            self.assertNotIn(adil_dialogue.social_turn(text), ("play", "cheer"), text)

    def test_uses_only_available_user_context(self):
        user = {"role": "user", "content": "I have an audition today."}
        self.assertEqual(social_cues.cue("I did it!", [user]), "cheer")
        self.assertEqual(social_cues.cue("It happened!", [dict(user, role="assistant")]), "")
        self.assertEqual(social_cues.cue("It happened!", [user]), "cheer")

    def test_guidance_does_not_copy_private_content(self):
        text = "The name is Cedar Fern. Play along."
        request = {"text": text, "model": cloud.MODELS[1], "cloud": True, "voiceStream": True}
        system, user = cloud.payload(request)["messages"]
        self.assertNotIn("Cedar Fern", system["content"])
        self.assertIn("joke", json.loads(user["content"])["response_style"])
        self.assertIn("joke", adil_dialogue.plain_input(request, []))
        self.assertNotIn("joke", adil_dialogue.plain_input({"text": "Calculate 31 times 6."}, []))

    @patch("adil.cloud.reply")
    def test_expressions(self, provider):
        for text, face in [
            (QUESTIONS[0], "Delighted"),
            (QUESTIONS[1], "Delighted"),
            (QUESTIONS[2], "Gentle"),
        ]:
            provider.return_value = {
                "spoken": "I wish you could share this moment with your aunt.",
                "details": "",
                "face": "Calm",
            }
            result = adil.call({"text": text, "cloud": True}, "", "test")
            self.assertEqual(result["face"], face)

    def test_emotional_context_does_not_swallow_drafting(self):
        text = QUESTIONS[-1]
        self.assertEqual(adil_dialogue.draft_limits({"text": text}), ("film",))
        self.assertFalse(adil_dialogue.social_turn(text))

    @patch("adil.cloud.reply")
    def test_expression_before_audio(self, provider):
        events = []

        def stream(d, k, emit):
            packet = {
                "partial": {"spoken": "That first sale is brilliant!", "details": "", "introComplete": True}
            }
            emit(packet)
            self.assertNotIn("face", packet["partial"])
            return dict(packet["partial"], face="Calm")

        provider.side_effect = stream
        result = adil.call(
            {"text": QUESTIONS[0], "cloud": True, "voiceStream": True}, "", "test", events.append
        )
        self.assertEqual(events[0]["partial"]["face"], "Delighted")
        self.assertEqual(result["face"], "Delighted")

    def test_uncertain_follow_up(self):
        prior = [{"role": "user", "content": "I'm afraid I failed that exam."}]
        self.assertEqual(social_cues.cue("It happened!", prior), "")
        self.assertEqual(social_cues.cue("I finally passed out."), "")

    @patch("adil.cloud.reply")
    def test_echoed_news_is_never_spoken(self, provider):
        events = []
        echo = "A stranger bought your very first painting!"
        new = "Someone loved your painting enough to take it home!"

        def stream(d, k, emit):
            emit({"partial": {"spoken": echo, "introComplete": True}})
            self.assertFalse(events)
            emit({"partial": {"spoken": echo, "details": new, "introComplete": True}})
            return {"spoken": echo, "details": new + " What a first sale!"}

        provider.side_effect = stream
        result = adil.call(
            {"text": QUESTIONS[0], "voiceStream": True, "cloud": True}, "", "test", events.append
        )
        self.assertEqual(result["spoken"], new)
        self.assertEqual(result["details"], "What a first sale!")
        self.assertNotIn(echo, str(events))
        self.assertEqual(events[0]["partial"]["face"], "Delighted")

    def test_cannot_speak_for_a_lost_relative(self):
        import comfort

        text = "My uncle died last year. We used to cook together. Just listen."
        for sentence in (
            "He would've loved the soup.",
            "Your uncle would be so proud.",
            "He would have understood better than anyone.",
        ):
            self.assertFalse(comfort.grounded_reflection({"spoken": sentence}, text, []))
        answer = {
            "spoken": "You miss getting to share a meal with him.",
            "details": "He would have loved it. A meal can feel different when someone is missing from the table.",
        }
        self.assertTrue(comfort.grounded_reflection(answer, text, []))
        self.assertNotIn("would have", str(answer))

    def test_address_is_not_a_draft_default(self):
        import verification

        for text, expected in (
            ("Invite them for lunch.", "Lunch tomorrow?"),
            ("Invite them to my house.", "Lunch tomorrow at my place?"),
        ):
            answer = {"spoken": "Lunch tomorrow at my place?", "details": ""}
            verification.clean_held(answer, text, [], True, False)
            self.assertEqual(answer["spoken"], expected)

    @patch("adil.cloud.reply")
    def test_cheer_includes_reason(self, provider):
        provider.return_value = {
            "spoken": "That's amazing!",
            "details": "Someone wanted your art in their home. What a milestone!",
        }
        reply = adil.call({"text": QUESTIONS[0], "cloud": True}, "", "test")
        self.assertEqual(reply["spoken"], "That's amazing! Someone wanted your art in their home.")
        self.assertEqual(reply["details"], "What a milestone!")

    @patch("adil.quota.status", return_value={})
    @patch("adil.call")
    def test_voice_budget_leaves_room_for_fallback(self, call, _quota):
        windows = []

        def attempt(request, key, model, emit):
            windows.append(request["_firstDeadline"] - adil.time.monotonic())
            return {"problem": "timeout"} if len(windows) == 1 else {"spoken": "It worked.", "details": ""}

        call.side_effect = attempt
        response = adil.live_answer(
            {"text": "Hi", "voiceStream": True, "answerBudgetMs": 8200},
            "test",
            lambda _: None,
            "chat",
            [cloud.MODELS[1], "freeai:auto"],
        )
        self.assertLessEqual(windows[0], 5.7)
        self.assertEqual(response["spoken"], "It worked.")

    def test_daypart_needs_evidence(self):
        import comfort

        ungrounded = "The project took up every morning."
        reply = {
            "spoken": ungrounded,
            "details": "Finishing the project changes the rhythm of your week. You can miss the routine.",
        }
        self.assertTrue(comfort.grounded_reflection(reply, "I finished my project.", []))
        self.assertNotIn("morning", reply["spoken"])
        self.assertTrue(
            comfort.grounded_reflection({"spoken": ungrounded}, "I worked on it every morning.", [])
        )
