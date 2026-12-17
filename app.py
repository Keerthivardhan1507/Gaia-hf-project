import os

os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")
import gradio as gr

from evaluate import questions, record, run_one, status

ITEMS = questions()


def overview():
    rows = []
    count = 0
    for n, item in enumerate(ITEMS, 1):
        result = record(item)
        count += bool(result["answer"])
        rows.append([n, result["status"], result["answer"], len(result["trace"])])
    return f"### {count} / {len(rows)} candidates · unscored", rows


def inspect_task(number):
    item = ITEMS[int(number)-1]
    row = record(item)
    return item["question"], row["answer"] or row["status"], row["trace"]


def generate(number, batch=False):
    if not os.getenv("GROQ_API_KEY"):
        raise gr.Error("Configure GROQ_API_KEY before running.")
    for n, item in enumerate(ITEMS, 1):
        if not batch and n != int(number):
            continue
        if status(item) != "Ready" or (batch and record(item)["answer"]):
            continue
        try:
            run_one(item)
        except Exception as exc:
            raise gr.Error("Run stopped. Check Groq access and quota. " + type(exc).__name__) from None
        yield (*overview(), *inspect_task(n), str(n))
    yield (*overview(), *inspect_task(number), str(number))


def resume(number):
    yield from generate(number, True)


with gr.Blocks(title="GAIA | Groq research") as demo:
    gr.Markdown("# GAIA · Groq research\nText questions only. Runs use Groq quota and web search. No scores are submitted.")
    label, rows = overview()
    progress = gr.Markdown(label)
    table = gr.Dataframe(value=rows, headers=["Question", "Status", "Answer", "Trace entries"],
                         interactive=False, max_height=320)
    choice = gr.Dropdown([str(n+1) for n in range(len(ITEMS))], value="1", label="Question number")
    prompt, answer, trace = inspect_task(1)
    question = gr.Textbox(value=prompt, label="Question", interactive=False)
    output = gr.Textbox(value=answer, label="Independent answer", interactive=False)
    with gr.Row():
        one = gr.Button("Run selected", variant="primary")
        all_tasks = gr.Button("Resume eligible questions")
    sources = gr.JSON(value=trace, label="Search evidence")
    choice.input(inspect_task, choice, [question, output, sources])
    for button, callback in [(one, generate), (all_tasks, resume)]:
        button.click(callback, choice, [progress, table, question, output, sources, choice],
                     concurrency_id="groq", concurrency_limit=1)


if __name__ == "__main__":
    password = os.getenv("APP_PASSWORD")
    if os.getenv("SPACE_ID") and not password:
        raise RuntimeError("Set APP_PASSWORD in Space Secrets before launching")
    demo.launch(auth=("owner", password) if password else None, share=False)
