"""
Strict Tier-3 Binary Judge for Forensic QA Re-evaluation

This judge implements a STRICT binary PASS/FAIL scoring protocol for Tier-3 queries:
- NO answer repair or correction (unlike legacy verifier)
- NO partial credit
- Proposition entailment evaluation only: Does the generated answer entail the ground-truth fact?
- Returns binary 1.0 (PASS) or 0.0 (FAIL)
- Uses independent model family from answer generator for unbiased evaluation

Judge Model Strategy:
- Primary: OpenAI o4-mini (different family from Groq's openai/gpt-oss-120b generator)
- Fallback 1: Google Gemini 2.0 Flash (if OpenAI unavailable)
- Fallback 2: Groq Mixtral (same provider as generator; NOT IDEAL but last resort with explicit logging)
- Temperature: 0.0 (deterministic PASS/FAIL output)
- Max tokens: 10 (binary response only)
"""

import json
import os
import time

from dotenv import load_dotenv

load_dotenv()

# Try to import required LLM clients
try:
    from openai import OpenAI as OpenAIClient

    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False
    OpenAIClient = None

try:
    import anthropic

    HAS_CLAUDE = True
except ImportError:
    HAS_CLAUDE = False

try:
    import google.generativeai as genai

    HAS_GEMINI = True
except ImportError:
    HAS_GEMINI = False


class StrictTier3Judge:
    """Strict binary PASS/FAIL judge for Tier-3 forensic queries."""

    def __init__(self, judge_model: str = "auto"):
        """
        Initialize the judge with a specified model.

        Args:
            judge_model: Model to use. Options:
                - "auto": Try OpenAI o4-mini first, fallback to Gemini 2.0 Flash, then Groq
                - "openai": Force OpenAI o4-mini
                - "gemini": Force Google Gemini 2.0 Flash
                - "groq": Force Groq (same family as generator; NOT RECOMMENDED)
                - "claude": Force Anthropic Claude (if available)
        """
        self.judge_model = judge_model
        self.model_used = None
        self.judge_client = None
        self.model_family = None
        self._initialize_judge()

    def _initialize_judge(self):
        """Initialize the appropriate judge client and model."""
        if self.judge_model == "auto":
            # Try in order: OpenAI (independent) > Groq (free, same family) > Gemini (not working)
            if self._try_openai():
                return
            if self._try_groq():
                print(
                    "⚠ NOTE: Using Groq (same provider as generator). Not independent, but free and available.",
                    flush=True,
                )
                return
            if self._try_gemini():
                return
            raise RuntimeError("No available LLM judge configured. Check API keys.")
        elif self.judge_model == "openai":
            if not self._try_openai():
                raise RuntimeError("OpenAI API key not configured.")
        elif self.judge_model == "gemini":
            if not self._try_gemini():
                raise RuntimeError("Google Gemini API key not configured.")
        elif self.judge_model == "groq":
            if not self._try_groq():
                raise RuntimeError("Groq API key not configured.")
        elif self.judge_model == "claude":
            if not self._try_claude():
                raise RuntimeError("Anthropic Claude API key not configured.")
        else:
            raise ValueError(f"Unknown judge model: {self.judge_model}")

    def _try_openai(self) -> bool:
        """Try to initialize OpenAI client."""
        api_key = os.getenv("OPENAI_API_KEY")
        # Note: The OPENAI_API_KEY env var contains a Groq key (gsk_ prefix)
        # Real OpenAI keys start with sk_
        if not api_key or api_key.startswith("gsk_"):  # Groq key, not OpenAI
            print("✗ OPENAI_API_KEY not configured (or contains Groq key)", flush=True)
            return False
        try:
            self.judge_client = OpenAIClient(api_key=api_key)
            self.model_used = "o2-mini"  # OpenAI's o2-mini reasoning model
            self.model_family = "OpenAI"
            print(
                f"✓ Initialized OpenAI judge: {self.model_used} (Temperature=0.0)",
                flush=True,
            )
            return True
        except Exception as e:
            print(f"✗ OpenAI initialization failed: {e}", flush=True)
            return False

    def _try_gemini(self) -> bool:
        """Try to initialize Google Gemini client."""
        if not HAS_GEMINI:
            print("✗ Google Gemini not installed.", flush=True)
            return False

        api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_AI_KEY")
        if not api_key:
            return False

        try:
            genai.configure(api_key=api_key)
            self.judge_client = genai.GenerativeModel("gemini-2.0-flash")
            self.model_used = "gemini-2.0-flash"
            self.model_family = "Google"
            print(
                f"✓ Initialized Google Gemini judge: {self.model_used} (Temperature=0.0)",
                flush=True,
            )
            return True
        except Exception as e:
            print(f"✗ Google Gemini initialization failed: {e}", flush=True)
            return False

    def _try_groq(self) -> bool:
        """Try to initialize Groq client (NOT PREFERRED)."""
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            return False
        try:
            self.judge_client = OpenAIClient(
                api_key=api_key, base_url="https://api.groq.com/openai/v1"
            )
            self.model_used = (
                "mixtral-8x7b-32768"  # Alternative: llama-3.1-70b-versatile
            )
            self.model_family = "Groq (NOT INDEPENDENT from generator)"
            print(
                f"⚠ Initialized Groq judge: {self.model_used} (Temperature=0.0)",
                flush=True,
            )
            print(
                "⚠ WARNING: Groq judge is same provider family as generator. Not ideal for independence.",
                flush=True,
            )
            return True
        except Exception as e:
            print(f"✗ Groq initialization failed: {e}", flush=True)
            return False

    def _try_claude(self) -> bool:
        """Try to initialize Anthropic Claude client."""
        if not HAS_CLAUDE:
            return False
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            return False
        try:
            self.judge_client = anthropic.Anthropic(api_key=api_key)
            self.model_used = "claude-3-5-sonnet-20241022"
            self.model_family = "Anthropic"
            print(
                f"✓ Initialized Anthropic Claude judge: {self.model_used} (Temperature=0.0)",
                flush=True,
            )
            return True
        except Exception as e:
            print(f"✗ Anthropic Claude initialization failed: {e}", flush=True)
            return False

    def judge_single(
        self, query: str, expected: str, actual: str, retry_count: int = 3
    ) -> tuple[float, str, str]:
        """
        Judge a single Tier-3 prediction with strict binary PASS/FAIL.

        Args:
            query: The forensic query
            expected: The ground-truth expected answer (the relational fact to verify)
            actual: The model-generated answer to judge
            retry_count: Number of retries on transient failures

        Returns:
            Tuple of (score: float (1.0 or 0.0), judgment: str ("PASS" or "FAIL"), justification: str)
        """
        if not self.judge_client or not self.model_used:
            raise RuntimeError("Judge not properly initialized.")

        prompt = f"""You are a strict, impartial digital forensics verification judge.

TASK: Evaluate if the generated answer ENTAILS the ground-truth relational fact.

Investigative Query: "{query}"

Ground-Truth Relational Fact: "{expected}"

Generated System Answer: "{actual}"

EVALUATION RUBRIC:
- Output PASS if the system answer fully entails (completely contains and confirms) the ground-truth fact without missing information, hallucinations, or contradictions.
- Output FAIL if the system answer:
  * Does not contain the ground-truth fact
  * Contains contradictory information
  * Provides only partial information (e.g., partial paths, truncated hashes)
  * Hallucinated information not supported by the forensic data
  * Rejects the query with phrases like "does not contain" or "no information"

CRITICAL: Do not attempt to repair, excuse, or correct minor inaccuracies. Judge the ORIGINAL answer exactly as provided.

Output format: First line is strictly one word: PASS or FAIL
Second line: One-line justification (20-50 words)

Example outputs:
PASS
Generated answer confirms the expected relational fact without omissions or contradictions.

FAIL
Generated answer rejects query or provides contradictory information about the relational association."""

        for attempt in range(retry_count):
            try:
                if self.model_family == "Google":
                    return self._judge_gemini(prompt, query, expected, actual)
                elif self.model_family == "Anthropic":
                    return self._judge_claude(prompt, query, expected, actual)
                else:  # OpenAI or Groq (both use OpenAI client)
                    return self._judge_openai(prompt, query, expected, actual, attempt)
            except Exception as e:
                if attempt < retry_count - 1:
                    wait_time = 2**attempt
                    print(
                        f"Judge error (attempt {attempt + 1}/{retry_count}): {e}. Retrying in {wait_time}s...",
                        flush=True,
                    )
                    time.sleep(wait_time)
                else:
                    print(
                        f"Judge failed after {retry_count} attempts: {e}. Marking as FAIL (safe default).",
                        flush=True,
                    )
                    return 0.0, "FAIL", "Error: Judge unavailable"

        return 0.0, "FAIL", "Error: Max retries exceeded"

    def _judge_openai(
        self, prompt: str, query: str, expected: str, actual: str, attempt: int
    ) -> tuple[float, str, str]:
        """Judge using OpenAI or Groq (both use OpenAI-compatible API)."""
        response = self.judge_client.chat.completions.create(
            model=self.model_used,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0,
            max_tokens=10,
        )

        result_text = response.choices[0].message.content.strip().upper()
        lines = [line.strip() for line in result_text.split("\n") if line.strip()]

        judgment = lines[0] if lines else "FAIL"
        judgment = judgment.strip(".,;\"'")
        justification = lines[1] if len(lines) > 1 else "No justification provided"

        score = 1.0 if judgment == "PASS" else 0.0
        return score, judgment, justification

    def _judge_gemini(
        self, prompt: str, query: str, expected: str, actual: str
    ) -> tuple[float, str, str]:
        """Judge using Google Gemini."""
        response = self.judge_client.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=0.0, max_output_tokens=10
            ),
        )

        result_text = response.text.strip().upper()
        lines = [line.strip() for line in result_text.split("\n") if line.strip()]

        judgment = lines[0] if lines else "FAIL"
        judgment = judgment.strip(".,;\"'")
        justification = lines[1] if len(lines) > 1 else "No justification provided"

        score = 1.0 if judgment == "PASS" else 0.0
        return score, judgment, justification

    def _judge_claude(
        self, prompt: str, query: str, expected: str, actual: str
    ) -> tuple[float, str, str]:
        """Judge using Anthropic Claude."""
        response = self.judge_client.messages.create(
            model=self.model_used,
            max_tokens=10,
            messages=[{"role": "user", "content": prompt}],
        )

        result_text = response.content[0].text.strip().upper()
        lines = [line.strip() for line in result_text.split("\n") if line.strip()]

        judgment = lines[0] if lines else "FAIL"
        judgment = judgment.strip(".,;\"'")
        justification = lines[1] if len(lines) > 1 else "No justification provided"

        score = 1.0 if judgment == "PASS" else 0.0
        return score, judgment, justification

    def judge_batch(
        self, predictions: list[dict], judge_model: str = "auto"
    ) -> list[dict]:
        """
        Judge a batch of predictions and add strict Tier-3 labels.

        Args:
            predictions: List of prediction dicts with fields:
                - query_id, dataset_id, tier, config, query, expected, actual, score (legacy)
            judge_model: Model override

        Returns:
            Updated predictions with new fields:
            - strict_score: float (1.0 or 0.0)
            - strict_judgment: str ("PASS" or "FAIL")
            - strict_justification: str (short explanation)
            - strict_judge_model: str (judge model used)
        """
        updated = []
        tier3_count = 0
        total_tier3 = sum(1 for p in predictions if p.get("tier") == "tier_3")

        print(
            f"\nJudging {total_tier3} Tier-3 predictions with strict binary judge ({self.model_family})..."
        )

        for i, pred in enumerate(predictions):
            if pred.get("tier") != "tier_3":
                # Non-Tier-3: copy as-is
                pred["strict_score"] = pred.get("score", 0.0)
                pred["strict_judgment"] = "N/A"
                pred["strict_justification"] = (
                    "Non-Tier-3 query (deterministic scoring)"
                )
                pred["strict_judge_model"] = "deterministic"
                updated.append(pred)
            else:
                # Tier-3: apply strict judge
                tier3_count += 1
                query = pred.get("query", "")
                expected = pred.get("expected", "")
                actual = pred.get("actual", "")

                score, judgment, justification = self.judge_single(
                    query, expected, actual
                )

                pred["strict_score"] = score
                pred["strict_judgment"] = judgment
                pred["strict_justification"] = justification
                pred["strict_judge_model"] = self.model_used

                if tier3_count % 5 == 0 or tier3_count == total_tier3:
                    print(
                        f"  [{tier3_count}/{total_tier3}] {pred['query_id']} ({pred['config']}) → {judgment}",
                        flush=True,
                    )

                updated.append(pred)

        return updated


def main():
    """Main entry point: Re-evaluate all Tier-3 predictions with strict judge."""

    print("=" * 80)
    print("STRICT TIER-3 RE-EVALUATION WITH INDEPENDENT JUDGE")
    print("=" * 80)

    # Initialize judge
    print("\n[Step 1] Initializing strict binary judge...")
    judge = StrictTier3Judge(judge_model="auto")
    print(f"Judge Model Family: {judge.model_family}")
    print(f"Judge Model: {judge.model_used}")

    # Load predictions
    print("\n[Step 2] Loading predictions...")
    with open("eval/raw_predictions.json", "r") as f:
        canonical_preds = json.load(f)
    print(f"Loaded {len(canonical_preds)} canonical predictions")

    with open("eval/heimvision_raw_predictions.json", "r") as f:
        heimvision_preds = json.load(f)
    print(f"Loaded {len(heimvision_preds)} HeimVision predictions")

    # Judge predictions
    print("\n[Step 3] Applying strict Tier-3 judge...")
    canonical_updated = judge.judge_batch(canonical_preds)
    heimvision_updated = judge.judge_batch(heimvision_preds)

    # Save updated predictions
    print("\n[Step 4] Saving strict judgments...")
    with open("eval/strict_tier3_predictions_canonical.json", "w") as f:
        json.dump(canonical_updated, f, indent=2)
    print("Saved to eval/strict_tier3_predictions_canonical.json")

    with open("eval/strict_tier3_predictions_heimvision.json", "w") as f:
        json.dump(heimvision_updated, f, indent=2)
    print("Saved to eval/strict_tier3_predictions_heimvision.json")

    # Summary
    print("\n[Step 5] Summary statistics...")
    canonical_tier3 = [p for p in canonical_updated if p.get("tier") == "tier_3"]
    heimvision_tier3 = [p for p in heimvision_updated if p.get("tier") == "tier_3"]

    print(f"Canonical Tier-3: {len(canonical_tier3)} predictions")
    print(f"HeimVision Tier-3: {len(heimvision_tier3)} predictions")

    pass_count_can = sum(1 for p in canonical_tier3 if p["strict_score"] == 1.0)
    pass_count_hv = sum(1 for p in heimvision_tier3 if p["strict_score"] == 1.0)

    print("\nStrict Tier-3 Pass Rates:")
    print(
        f"  Canonical: {pass_count_can}/{len(canonical_tier3)} ({100 * pass_count_can / len(canonical_tier3):.1f}%)"
    )
    print(
        f"  HeimVision: {pass_count_hv}/{len(heimvision_tier3)} ({100 * pass_count_hv / len(heimvision_tier3):.1f}%)"
    )

    print("\n" + "=" * 80)
    print("STRICT TIER-3 RE-EVALUATION COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    main()
