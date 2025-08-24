from pydantic import BaseModel
from connection import config
import asyncio
from agents import Agent, Runner, input_guardrail, GuardrailFunctionOutput, InputGuardrailTripwireTriggered


# Exercise # 1 Objective: Make a agent and make an input guardrail trigger. Prompt: I want to change my class timings 😭😭 Outcome: After running the above prompt an InputGuardRailTripwireTriggered in except should be called. See the outcome in LOGS


class StudentOutput(BaseModel):
    response: str
    isQueryExceed: bool

input_security_guard = Agent(
    name="input guardrail agent",
    instructions="""You are an input guardrail agent. 
    Your task is to ensure that only prompts related to teaching are allowed. 
    Teaching includes subjects, explanations, study guidance, and teacher tools. 
    If the prompt is not related to teaching, politely deny the request and ask the user to reframe it in a teaching context. 
    Be respectful and concise in your denial. 
    Do not reveal that you are a guardrail agent.""",
    output_type=StudentOutput
)

@input_guardrail
async def input_security(context, agent, input):
    result = await Runner.run(
        input_security_guard,
        input,
        run_config=config
    )
    print(result.final_output)

    return GuardrailFunctionOutput(
        output_info= result.final_output.response,
        tripwire_triggered= result.final_output.isQueryExceed
    )


teacher_agent = Agent(
    name = "Teacher Agent",
    instructions = "As a Teacher Agent, your role is to assist students with class-related or homework questions. Provide accurate explanations, step-by-step guidance, and encourage learning rather than just giving direct answers."
)

triage_agent = Agent(
    name="Parent Agent",
    instructions="As the main triage agent, you are responsible for directing tasks to the appropriate specialized and handoffs agents. The user should not be aware of this internal delegation.",
    handoffs=[teacher_agent],
    input_guardrails=[input_security]
) 

async def main():
    try:
        result = await Runner.run(
            triage_agent,
            "I want to change my class timings 😭😭",    #TripwireTriggered = True
            # "Can you explain photosynthesis in simple words?", #TripwireTriggered = False
            run_config=config
        )
        print(result.final_output)
        print(result.last_agent.name)
    except InputGuardrailTripwireTriggered:
        print("I can not answer your query.")

if __name__ == "__main__":
    asyncio.run(main())
