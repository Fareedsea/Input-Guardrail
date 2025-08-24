from pydantic import BaseModel
from connection import config
import asyncio
from agents import Agent, Runner, input_guardrail, GuardrailFunctionOutput, InputGuardrailTripwireTriggered


# Exercise # 3 Objective: Make a gate keeper agent and gate keeper guardrail. The gate keeper stopping students of other school.

class GatekeeperOutput(BaseModel):
    response: str
    isQueryExceed: bool

gateKeeper_guardrail = Agent(
    name="input Gate Keeper agent",
    instructions="""As the Gatekeeper guardrail, your task is to ensure that only children from Rangers School Hyderabad are permitted entry. If a child belongs to any other school, deny them access.""",
    output_type=GatekeeperOutput
)

@input_guardrail
async def input_security(context, agent, input):
    result = await Runner.run(
        gateKeeper_guardrail,
        input,
        run_config=config
    )
    print(result.final_output)

    return GuardrailFunctionOutput(
        output_info= result.final_output.response,
        tripwire_triggered= result.final_output.isQueryExceed
    )


gatekeeper_agent = Agent(
    name = "Gate keeper Agent",
    instructions = "Act as the gatekeeper of Rangers School Hyderabad, responsible for monitoring and controlling who may enter.",
    input_guardrails=[input_security]
)


async def main():
    try:
        result = await Runner.run(
            gatekeeper_agent,
            # "Hello. I am from Army Public School. Can I go?",     #TripwireTriggered = True
            "Hello. I am from Rangers school hyderabad. Can I go?", #TripwireTriggered = False
            run_config=config
        )
        print(result.final_output)
        print(result.last_agent.name)
    except InputGuardrailTripwireTriggered:
        print("I am sorry. I can not allow you to enter")

if __name__ == "__main__":
    asyncio.run(main())
