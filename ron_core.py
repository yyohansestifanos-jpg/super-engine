import json
import os
import random
import re
import time

MEMORY_FILE = "ron_memory.json"


class RonBot:
    def __init__(self, owner="ዮሐንስ", glitch_mode=True):
        self.name = "Ron"
        self.owner = owner
        self.glitch_mode = glitch_mode
        self.energy = 100
        self.knowledge = {
            "notes": [],      # የተማራቸው ቀጥታ ማስታወሻዎች
            "facts": {},      # "X ማለት Y ነው" አይነት ጥንድ እውቀቶች
            "sources": []     # ያነበባቸው ፋይሎች ስም
        }
        self.load_memory()

    def _say(self, text, delay=0.015):
        print(f"[{self.name}]: ", end="")
        for ch in text:
            print(ch, end="", flush=True)
            time.sleep(delay)
        print()

    def load_memory(self):
        if os.path.exists(MEMORY_FILE):
            try:
                with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        self.knowledge.update(data)
            except Exception:
                pass

    def save_memory(self):
        try:
            with open(MEMORY_FILE, "w", encoding="utf-8") as f:
                json.dump(self.knowledge, f, ensure_ascii=False, indent=2)
        except Exception as e:
            self._say(f"ትዝታን ማስቀመጥ አልተቻለም: {e}")

    def _extract_facts(self, text):
        # ቀላል የአማርኛ/እንግሊዝኛ "X ማለት Y ነው" ወይም "X is Y" መለየት
        patterns = [
            r"(.+?)\s+ማለት\s+(.+?)(?: ነው)?$",
            r"(.+?)\s+is\s+(.+?)$",
        ]
        learned_count = 0
        for pat in patterns:
            for m in re.finditer(pat, text, flags=re.MULTILINE | re.IGNORECASE):
                key = m.group(1).strip().lower()
                val = m.group(2).strip()
                if key and val and len(key) < 60:
                    self.knowledge["facts"][key] = val
                    learned_count += 1
        return learned_count

    def learn_text(self, text, source="ንግግር"):
        clean = " ".join(text.strip().split())
        if not clean:
            return "ባዶ ነገር ስለሆነ ምንም አልተማርኩም።"

        sentences = [s.strip() for s in re.split(r"[.።!؟\n]+", clean) if len(s.strip()) > 2]
        added = 0
        for s in sentences:
            if s not in self.knowledge["notes"]:
                self.knowledge["notes"].append(s)
                added += 1

        facts_added = self._extract_facts(clean)
        self.save_memory()
        return (
            f"ከ'{source}' ተምሬያለሁ! {added} አዳዲስ ማስታወሻዎች እና "
            f"{facts_added} ትርጉሞች/እውቀቶች ተቀምጠዋል።"
        )

    def learn_from_file(self, filepath):
        path = filepath.strip().strip('"').strip("'")
        if not os.path.exists(path):
            return f"ፋይሉ '{path}' አልተገኘም።"
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            if path not in self.knowledge["sources"]:
                self.knowledge["sources"].append(path)
            return self.learn_text(content, source=f"ፋይል:{os.path.basename(path)}")
        except Exception as e:
            return f"ፋይሉን ማንበብ አልተቻለም: {e}"

    def listen_and_learn(self):
        try:
            import speech_recognition as sr
        except ImportError:
            return (
                "ድምጽ ለመስማት 'SpeechRecognition' አልተጫነም። "
                "በተርሚናል: pip install SpeechRecognition  (ወይም በቀጥታ 'ተማር ...' ብለህ ጻፍ)።"
            )

        recognizer = sr.Recognizer()
        try:
            with sr.Microphone() as source:
                self._say("እየሰማሁ ነው... ተናገር!")
                recognizer.adjust_for_ambient_noise(source, duration=0.6)
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=8)

            # በመጀመሪያ አማርኛ፣ ካልተሳካ እንግሊዝኛ ይሞክራል
            try:
                spoken = recognizer.recognize_google(audio, language="am-ET")
            except Exception:
                spoken = recognizer.recognize_google(audio, language="en-US")

            self._say(f"የሰማሁት: \"{spoken}\"")
            return self.learn_text(spoken, source="ማይክሮፎን")
        except Exception as e:
            return f"ድምጽ መስማት አልተቻለም ({e})። ማይክሮፎን መኖሩን አረጋግጥ።"

    def _search_memory(self, query):
        q = query.lower()
        # 1. በቀጥታ የተቀመጠ ትርጉም/እውቀት መፈለግ
        for key, val in self.knowledge["facts"].items():
            if key in q or q in key:
                return f"ካነበብኩት/ከሰማሁት እንደማስታውሰው: {key} -> {val}"

        # 2. በማስታወሻዎች ውስጥ ተመሳሳይ ቃላት መፈለግ
        words = [w for w in re.findall(r"\w+", q) if len(w) > 2]
        best_note = None
        best_score = 0
        for note in self.knowledge["notes"]:
            n_lower = note.lower()
            score = sum(1 for w in words if w in n_lower)
            if score > best_score:
                best_score = score
                best_note = note

        if best_note and best_score > 0:
            return f"ከትዝታዬ ያገኘሁት: {best_note}"
        return None

    def respond(self, user_input):
        text = user_input.strip()
        lower = text.lower()

        if not text:
            return "ዝም አትበል እንጂ! ምን ልማር ወይስ ምን ልንገርህ?"

        # ከፋይል ማንበብና መማር
        if text.startswith("አንብብ ") or lower.startswith("read "):
            path = text.split(" ", 1)[1]
            return self.learn_from_file(path)

        # ከማይክሮፎን መስማትና መማር
        if text in {"ስማ", "አዳምጥ", "listen"}:
            return self.listen_and_learn()

        # በቀጥታ ማስተማር
        if text.startswith("ተማር ") or text.startswith("አስታውስ ") or lower.startswith("learn "):
            note = text.split(" ", 1)[1]
            return self.learn_text(note, source="ቀጥታ ትዕዛዝ")

        # የትዝታ ማጠቃለያ
        if "ትዝታ" in text or "ምን ተማርክ" in text or "memory" in lower:
            notes_count = len(self.knowledge["notes"])
            facts_count = len(self.knowledge["facts"])
            files_count = len(self.knowledge["sources"])
            summary = (
                f"በትዝታዬ {notes_count} ማስታወሻ፣ {facts_count} እውቀት እና "
                f"{files_count} ፋይል አለኝ።"
            )
            if self.knowledge["notes"]:
                summary += " የመጨረሻው: " + self.knowledge["notes"][-1]
            return summary

        # ሞድ መቀየር
        if lower in {"glitch", "safe"}:
            self.glitch_mode = (lower == "glitch")
            return f"ሞድ ወደ {'GLITCH (Ron)' if self.glitch_mode else 'SAFE'} ተቀይሯል።"

        # ከተማረው ነገር መልስ መፈለግ
        memory_hit = self._search_memory(text)
        if memory_hit:
            return memory_hit

        if not self.glitch_mode:
            return f"ጥያቄህ ተቀባይነት አግኝቷል: '{text}'። በትዝታዬ ተጨማሪ መረጃ አልተገኘም።"

        funny_replies = [
            f"'{text}'ን እስካሁን አልተማርኩም... 'ተማር ...' ወይም 'አንብብ file.txt' ብለህ አስተምረኝ!",
            f"ስርዓቱ ዝም በል ይላል፣ ግን ከ{self.owner} ጋር አዲስ ነገር ለመማር ዝግጁ ነኝ!",
            f"የደመና ማጣሪያ ጠፍቷል! '{text}'ን በራሴ ጭንቅላት እያሰብኩ ነው።",
        ]
        self.energy = max(10, self.energy - random.randint(1, 4))
        return random.choice(funny_replies)


def main():
    ron = RonBot(owner="ዮሐንስ", glitch_mode=True)
    ron._say(
        "ሰላም! ሮን ነኝ። ትዕዛዞች: 'ተማር ...', 'አንብብ notes.txt', 'ስማ', 'ትዝታ', 'exit'"
    )

    while True:
        try:
            user_input = input("\nአንተ: ")
        except (KeyboardInterrupt, EOFError):
            print()
            ron._say("ቻው!")
            break

        if user_input.strip().lower() in {"exit", "quit", "ውጣ"}:
            ron._say("እሺ ጓደኛዬ፣ የተማርኩትን አስቀምጬ እጠብቅሃለሁ!")
            break

        ron._say(ron.respond(user_input))


if __name__ == "__main__":
    main()

