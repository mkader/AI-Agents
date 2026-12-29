```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Script as Python Script (main.py)
    participant SDK as Agents SDK (Runner / Trace)
    participant AzureLLM as Azure OpenAI Responses API<br/>(LLM_DEPLOYMENT / GPT-4.1)
    participant AzureImg as Azure Image Deployment<br/>(IMAGE_DEPLOYMENT / gpt-image-1.5)
    participant LocalOS as Local Filesystem & OS Viewer

    Note over Script: Setup Phase
    Script->>Script: load_dotenv() & read AZURE_OPENAI_* env vars
    Script->>Script: Init AsyncOpenAI(base_url=".../openai/v1/",<br/>headers={"x-ms-oai-image-generation-deployment": IMAGE_DEPLOYMENT,<br/>"api_version": "preview"})
    Script->>SDK: Wrap client in OpenAIResponsesModel(LLM_DEPLOYMENT)
    Script->>SDK: Create Agent(instructions=STYLE_GUIDELINES,<br/>tools=[ImageGenerationTool(quality="high", size="1536x1024")])

    Note over Script,AzureImg: Execution Phase
    User->>Script: Run asyncio.run(main())
    Script->>SDK: Enter trace("Image generation")
    Script->>SDK: await Runner.run(agent, "an agent generating an image")
    activate SDK

    SDK->>AzureLLM: POST /openai/v1/responses<br/>(prompt, style instructions, image_generation tool config,<br/>header: x-ms-oai-image-generation-deployment)
    activate AzureLLM

    Note over AzureLLM: LLM applies style guidelines &<br/>decides to invoke hosted image_generation tool
    AzureLLM->>AzureImg: Route server-side image_generation call<br/>(enriched prompt, model="gpt-image-1.5",<br/>quality="high", size="1536x1024")
    activate AzureImg
    AzureImg-->>AzureLLM: Return generated image (base64 result)
    deactivate AzureImg

    Note over AzureLLM: LLM composes final text output
    AzureLLM-->>SDK: Response with new_items:<br/>1) image_generation_call (base64 result)<br/>2) final_output text
    deactivate AzureLLM

    SDK-->>Script: Return RunResult (close trace span)
    deactivate SDK

    Note over Script,LocalOS: Output Phase
    Script->>User: print(result.final_output)

    loop For each item in result.new_items
        opt item.type == "tool_call_item" and raw_item.type == "image_generation_call"
            Script->>LocalOS: os.makedirs("gen_images", exist_ok=True)
            Script->>LocalOS: base64.b64decode(img_result) -> write<br/>"gen_images/agent_image_generation.png"
            Script->>LocalOS: open_file(image_path)<br/>(open / os.startfile / xdg-open)
            LocalOS-->>User: Display generated PNG image
        end
    end
'''
