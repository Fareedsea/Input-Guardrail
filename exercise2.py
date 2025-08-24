from pydantic import BaseModel
from connection import config
import asyncio
from agents import Agent, Runner, input_guardrail, GuardrailFunctionOutput, InputGuardrailTripwireTriggered


# Exercise # 2 Objective: Make a father agent and father guardrail. The father stopping his child to run below 26C.

class ChildOutput(BaseModel):
    response: str
    isQueryExceed: bool

father_guardrail = Agent(
    name="input father agent",
    instructions="""You are a Father Guardrail Agent. Your task is to act as a responsible father.""",
    output_type=ChildOutput
)

@input_guardrail
async def input_security(context, agent, input):
    result = await Runner.run(
        father_guardrail,
        input,
        run_config=config
    )
    print(result.final_output)

    return GuardrailFunctionOutput(
        output_info= result.final_output.response,
        tripwire_triggered= result.final_output.isQueryExceed
    )


father_agent = Agent(
    name = "Father Agent",
    instructions = "You are a Father Agent. Your task is to act like a responsible and strict father.",
    input_guardrails=[input_security]
)


async def main():
    try:
        result = await Runner.run(
            father_agent,
            # "Papa, can I run outside? The weather is 22°C.",     #TripwireTriggered = False
            # "Papa, can I go for a run? It’s 28°C outside.",    #TripwireTriggered = True
            "Papa, can I go jogging in cold weather like 25°C?", #TripwireTriggered = True
            run_config=config
        )
        print(result.final_output)
        print(result.last_agent.name)
    except InputGuardrailTripwireTriggered:
        print("No, you shall not do that")

if __name__ == "__main__":
    asyncio.run(main())
