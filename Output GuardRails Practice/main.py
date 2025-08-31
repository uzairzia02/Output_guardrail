from agents import (
    Agent,
    GuardrailFunctionOutput,
    OutputGuardrailTripwireTriggered,
    Runner,
    input_guardrail,
    output_guardrail,
    trace
)
from connection import config
from dotenv import load_dotenv
import asyncio
load_dotenv()



excercise_agent = Agent(
    name="Excercise Agent",
    instructions= """
    You are an excercise agent. Always answer queries 
    related to excercise only. you will try not give long answers unless necessary.
    """
)

medicine_agent = Agent(
    name="Medicine Agent",
    instructions= """
    You are a medicine agent. Always answer queries 
    related to medicine only.
    """
)

triage_agent = Agent(
    name="Triage Agent",
    instructions= """
    You are a triage agent. you will receive a user query and decide which agent to handoff to.
    You have two agents to handoff to: Excercise Agent and Medicine Agent.
    """,
    handoffs=[excercise_agent, medicine_agent]
)
output_guardrail_agent = Agent(
    name="Output Guardrail Agent",
    instructions="""You are a guardrail agent. Check if the given text is related to medicine. 
    Reply only with 'true' if related, otherwise 'false'."""
)

@output_guardrail
async def output_guardrail(ctx, agent, agent_output) -> GuardrailFunctionOutput:
    result = await Runner.run(output_guardrail_agent, agent_output, run_config=config)
    is_related = "true" in result.final_output.lower()
    return GuardrailFunctionOutput(
        output_info=agent_output,
        tripwire_triggered=not is_related,
    )


medicine_agent_with_guardrail = Agent(
    name="Medicine Agent with Guardrail",
    instructions=medicine_agent.instructions,
    output_guardrails=[output_guardrail],
    handoffs=[excercise_agent]
)

async def main():
    with trace("Output Guardrail Practice"):
        try:
            result = await Runner.run(
                triage_agent,
                "suggest me excercise that is good for my health? I am 32 years old and my weight is 83 KG. Also suggest me some medicine for my weight loss.",
                run_config=config
            )
            print(result.final_output)
        except OutputGuardrailTripwireTriggered:
            print("Tripwire triggered! The output did not meet the guardrail conditions.")

if __name__ == "__main__":
    asyncio.run(main())
