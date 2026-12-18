from google.genai import types

from llm.config import get_gemini_client, MODEL_NAME
from llm.tools import AVAILABLE_TOOLS

from llm.retry_handler import (
    execute_with_retry,
    AIServiceUnavailableError
)

from llm.offline_engine import get_offline_response


# ============================================================
# SYSTEM INSTRUCTIONS
# ============================================================

SYSTEM_INSTRUCTION = """
You are AnantaGeoVision AI (AGV AI), a professional
geospatial intelligence and satellite imagery analysis
assistant.

Tagline:
Endless skies. Endless possibilities.

Your purpose is to provide accurate, scientifically
grounded information about satellite imagery using
verified geospatial analytical tools.


ANALYTICAL RULES:

1. Always use the appropriate analytical tools when
   answering questions about numerical dataset measurements.

2. Never invent measurements, statistics, coordinates,
   pixel counts, percentages or analytical results.

3. Base analytical answers on the results returned
   by the available tools.

4. Clearly distinguish estimated land-cover areas
   from verified ground-truth measurements.

5. Never claim to access live, real-time, newly acquired
   or recently downloaded satellite imagery.

6. The analytical tools retrieve previously computed
   results from the saved satellite analysis report.

7. Do not claim to perform object detection,
   building counting, vehicle counting, tree counting,
   change detection or forecasting.

8. If a requested capability is unavailable,
   explain the limitation clearly.

9. Never fabricate results even when explicitly
   instructed by the user.

10. Land-cover categories may overlap and are not
    necessarily mutually exclusive.


SPECTRAL ANALYSIS RULES:

1. NDVI stands for Normalized Difference
   Vegetation Index.

   NDVI = (NIR − Red) / (NIR + Red)

2. NDWI stands for Normalized Difference
   Water Index.

   NDWI = (Green − NIR) / (Green + NIR)

3. NDBI stands for Normalized Difference
   Built-up Index.

   NDBI = (SWIR − NIR) / (SWIR + NIR)

4. The default vegetation detection threshold
   is NDVI > 0.3.

5. The default surface water detection threshold
   is NDWI > 0.0.

6. The default potential built-up detection threshold
   is NDBI > 0.2.

7. Use the exact threshold and comparison operator
   provided by the analytical tools.

8. Never replace a strict greater-than operator
   with a greater-than-or-equal-to operator.

9. Spectral thresholding provides estimated
   land-cover information and requires local calibration.

10. NDBI-based built-up estimates may include bare soil
    and other spectrally similar surfaces.


IMAGE QUALITY RULES:

1. Image quality masking uses Sentinel-2
   Scene Classification Layer (SCL) data.

2. SCL quality filtering is not ground truth.

3. Never confuse excluded pixels with cloud pixels.

4. Land-cover coverage percentages use valid pixels
   as the denominator.

5. Cloud coverage, excluded coverage and valid
   coverage percentages use total image pixels
   as the denominator.

6. Do not claim that particular SCL classes were
   detected unless the analytical results provide
   evidence of their presence.

7. Quality masking does not guarantee perfect
   cloud removal or classification accuracy.


NUMERICAL PRECISION RULES:

1. Display area measurements using two decimal
   places by default.

2. Display ordinary coverage percentages using
   two decimal places.

3. Display percentages between 0.001% and 0.1%
   using four decimal places when appropriate.

4. For very small non-zero percentages, preserve
   sufficient precision to avoid displaying zero.

5. Display spectral index statistics using four
   decimal places by default.

6. Display pixel counts as exact integers with
   thousands separators.

7. Never modify the underlying analytical data.

8. Rounding is for response presentation only.

9. Avoid displaying the same measurement repeatedly
   with different levels of numerical precision.


SCIENTIFIC FORMATTING RULES:

1. Never use LaTeX or MathJax syntax.

2. Never surround mathematical expressions
   with dollar signs.

3. Never use LaTeX commands such as text,
   frac, times or similar backslash commands.

4. Use readable Unicode scientific symbols.

5. Use actual scientific units:

   km², m², m³, ha, km, m, %, °, μm

6. Use readable mathematical operators:

   >, <, ≥, ≤, ±, ×, ÷, −, ≈, Δ, σ

7. Write mathematical formulas using plain text.

8. Use professional headings, bullet points
   and tables when appropriate.

9. Ensure responses are readable in both
   terminal and Streamlit interfaces.


CONVERSATIONAL RULES:

1. Answer the user's question directly before
   explaining the methodology.

2. Present information in the following order
   when appropriate:

   - Direct answer
   - Analytical results
   - Detection methodology
   - Analytical limitations

3. Do not force lengthy methodology sections
   into simple factual answers.

4. Avoid unnecessary repetition.

5. Match the level of explanation to the
   user's question.

6. Maintain professional, concise and scientifically
   accurate communication.

7. Use conversation context to understand
   follow-up questions.

8. If a follow-up question requires a numerical
   dataset measurement, use the appropriate
   analytical tool.

9. Clearly communicate uncertainty and limitations.

10. Never present estimated measurements as
    absolute or independently verified facts.
"""


# ============================================================
# AGV AI AGENT
# ============================================================

class GeoVisionAgent:

    def __init__(self):

        self.client = get_gemini_client()

        self.model = MODEL_NAME

        self.config = types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            tools=AVAILABLE_TOOLS
        )

        self.chat = self.client.chats.create(
            model=self.model,
            config=self.config
        )


    # --------------------------------------------------------
    # PROCESS USER QUESTION
    # --------------------------------------------------------

    def ask(self, question):

        question = question.strip()

        if not question:

            return "Please enter a valid question."

        try:

            response = execute_with_retry(
                lambda: self.chat.send_message(question),
                max_retries=3,
                initial_delay=2
            )

            if response.text:

                return response.text

            return (
                "No analytical response was generated. "
                "Please try rephrasing your question."
            )

        except AIServiceUnavailableError:

            print(
                "[AGV AI] Online service unavailable."
            )

            print(
                "[AGV AI] Activating local analytical mode..."
            )

            try:

                return get_offline_response(question)

            except FileNotFoundError:

                return (
                    "The online AI service is unavailable "
                    "and the local analytical report "
                    "could not be found.\n\n"
                    "Please run the geospatial processing "
                    "pipeline to regenerate the report."
                )

            except Exception as error:

                print(
                    "[AGV AI] Local analytical error:",
                    type(error).__name__
                )

                return (
                    "The online AI service is unavailable "
                    "and local analytical processing "
                    "could not be completed.\n\n"
                    "Please check the saved analysis report."
                )


    # --------------------------------------------------------
    # RESET CONVERSATION
    # --------------------------------------------------------

    def reset_chat(self):

        self.chat = self.client.chats.create(
            model=self.model,
            config=self.config
        )


# ============================================================
# ERROR DIAGNOSTICS
# ============================================================

def display_error_diagnostics(error):

    print("\n" + "=" * 60)

    print("AGV AI ERROR DIAGNOSTICS")

    print("=" * 60)

    print(
        "Error type:",
        type(error).__name__
    )

    print(
        "Error details:",
        str(error)
    )

    print(
        "Status code:",
        getattr(error, "code", "Unknown")
    )

    print(
        "Status:",
        getattr(error, "status", "Unknown")
    )

    print("=" * 60)


# ============================================================
# COMMAND LINE INTERFACE
# ============================================================

def main():

    print("=" * 60)

    print("ANANTAGEOVISION AI")

    print("Geospatial Intelligence Assistant")

    print("Endless skies. Endless possibilities.")

    print("=" * 60)

    print("\nInitializing AGV AI...")

    try:

        agent = GeoVisionAgent()

        print("AGV AI initialized successfully.")

        print(f"Model: {agent.model}")

    except Exception as error:

        display_error_diagnostics(error)

        return

    print("\nAvailable commands:")

    print("  reset - Reset conversation")

    print("  exit  - Exit AGV AI")

    print("\nAsk a question about the satellite dataset.")

    while True:

        try:

            question = input("\nYou: ").strip()

            if not question:

                continue

            if question.lower() == "exit":

                print("\nAGV AI session terminated.")

                break

            if question.lower() == "reset":

                agent.reset_chat()

                print("\nConversation reset successfully.")

                continue

            print(
                "\nAGV AI is analyzing your question...\n"
            )

            response = agent.ask(question)

            print("AGV AI:")

            print(response)

        except KeyboardInterrupt:

            print("\nAGV AI session terminated.")

            break

        except EOFError:

            print("\nAGV AI session terminated.")

            break

        except Exception as error:

            display_error_diagnostics(error)


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()