import streamlit as st
from io import BytesIO
from time import sleep
from pathlib import Path

import helium
from PIL import Image
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

from smolagents import CodeAgent, tool, LiteLLMModel
from smolagents.agents import ActionStep

# Page configuration
st.set_page_config(
    page_title="Web Browser Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("🤖 Web Browser Automation Agent")
st.markdown("Automate web browsing tasks with AI-powered agents")

# Initialize session state
if "driver" not in st.session_state:
    st.session_state.driver = None
if "agent" not in st.session_state:
    st.session_state.agent = None
if "screenshots" not in st.session_state:
    st.session_state.screenshots = []

# Sidebar configuration
with st.sidebar:
    st.header("⚙️ Configuration")
    
    # vLLM Configuration
    st.subheader("vLLM Endpoint")
    api_base = st.text_input(
        "API Base URL",
        value="http://localhost:8000/v1",
        help="URL to your vLLM server"
    )
    model_id = st.text_input(
        "Model ID",
        value="Qwen/Qwen3-VL-8B-Instruct",
        help="Model name or ID served by vLLM"
    )
    api_key = st.text_input(
        "API Key",
        value="",
        type="password",
        help="Leave empty if your vLLM doesn't require authentication"
    )
    temperature = st.slider("Temperature", 0.0, 1.0, 0.2, 0.1)
    
    st.divider()
    
    # Browser Configuration
    st.subheader("Browser Settings")
    headless = st.checkbox("Headless Mode", value=False)
    max_steps = st.slider("Max Steps", 1, 50, 20)
    
    st.divider()
    
    # Control Buttons
    st.subheader("Controls")
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🚀 Initialize", use_container_width=True):
            with st.spinner("Initializing..."):
                try:
                    # Configure Chrome options
                    chrome_options = webdriver.ChromeOptions()
                    chrome_options.add_argument("--force-device-scale-factor=1")
                    chrome_options.add_argument("--window-size=1000,1350")
                    chrome_options.add_argument("--disable-pdf-viewer")
                    chrome_options.add_argument("--window-position=0,0")
                    
                    if headless:
                        chrome_options.add_argument("--headless")
                    
                    # Initialize browser
                    st.session_state.driver = helium.start_chrome(
                        headless=headless,
                        options=chrome_options
                    )
                    
                    # Define tools
                    @tool
                    def search_item_ctrl_f(text: str, nth_result: int = 1) -> str:
                        """Searches for text on the current page via Ctrl + F."""
                        elements = st.session_state.driver.find_elements(
                            By.XPATH, f"//*[contains(text(), '{text}')]"
                        )
                        if nth_result > len(elements):
                            raise Exception(
                                f"Match n°{nth_result} not found (only {len(elements)} matches found)"
                            )
                        result = f"Found {len(elements)} matches for '{text}'."
                        elem = elements[nth_result - 1]
                        st.session_state.driver.execute_script(
                            "arguments[0].scrollIntoView(true);", elem
                        )
                        result += f" Focused on element {nth_result} of {len(elements)}"
                        return result
                    
                    @tool
                    def go_back() -> None:
                        """Goes back to previous page."""
                        st.session_state.driver.back()
                    
                    @tool
                    def close_popups() -> str:
                        """Closes any visible modal or pop-up on the page."""
                        webdriver.ActionChains(st.session_state.driver).send_keys(Keys.ESCAPE).perform()
                        return "Popup closed"
                    
                    # Screenshot callback
                    def save_screenshot(memory_step: ActionStep, agent: CodeAgent) -> None:
                        sleep(0.5)
                        try:
                            png_bytes = st.session_state.driver.get_screenshot_as_png()
                            image = Image.open(BytesIO(png_bytes))
                            st.session_state.screenshots.append(image)
                        except Exception as e:
                            st.warning(f"Screenshot failed: {str(e)}")
                    
                    # Initialize model
                    model = LiteLLMModel(
                        model_id=model_id,
                        api_base=api_base,
                        api_key=api_key if api_key else "",
                        custom_llm_provider="openai",
                        temperature=temperature,
                    )
                    
                    # Create agent
                    st.session_state.agent = CodeAgent(
                        tools=[go_back, close_popups, search_item_ctrl_f],
                        model=model,
                        additional_authorized_imports=["helium"],
                        step_callbacks=[save_screenshot],
                        max_steps=max_steps,
                        verbosity_level=1,
                    )
                    
                    # Import helium
                    st.session_state.agent.python_executor("from helium import *")
                    
                    st.success("✅ Agent initialized successfully!")
                    st.session_state.screenshots = []
                    
                except Exception as e:
                    st.error(f"❌ Initialization failed: {str(e)}")
    
    with col2:
        if st.button("🛑 Close", use_container_width=True):
            if st.session_state.driver:
                st.session_state.driver.quit()
                st.session_state.driver = None
                st.session_state.agent = None
                st.session_state.screenshots = []
                st.success("✅ Browser closed")

# Main content area
if st.session_state.agent is None:
    st.info("👈 Configure and click **Initialize** in the sidebar to start")
else:
    st.success("✅ Agent is ready!")
    
    # Helium instructions
    helium_instructions = """
You can use helium to access websites. The helium driver is already managed.
We've already ran "from helium import *"

To navigate:
    go_to('example.com')

To click elements by text:
    click("Button Text")
    click(Link("Link Text"))

To scroll:
    scroll_down(num_pixels=1200)
    scroll_up(num_pixels=600)

To close popups:
    close_popups()

To check if element exists:
    if Text('Accept cookies?').exists():
        click('I accept')

To search text on page:
    search_item_ctrl_f("search term", nth_result=1)

To go back:
    go_back()
"""
    
    # Task input
    st.subheader("📝 Task")
    task_template = st.selectbox(
        "Choose a template or write custom",
        [
            "Custom",
            "Wikipedia Search",
            "GitHub Trending",
            "Product Search"
        ]
    )
    
    if task_template == "Wikipedia Search":
        task = st.text_area(
            "Task",
            value="Please navigate to https://en.wikipedia.org/wiki/Chicago and give me a sentence containing the word '1992' that mentions a construction accident.",
            height=100
        )
    elif task_template == "GitHub Trending":
        task = st.text_area(
            "Task",
            value="Navigate to github.com/trending and give me the name of the top trending repository and its stars count.",
            height=100
        )
    elif task_template == "Product Search":
        task = st.text_area(
            "Task",
            value="Navigate to https://example.com and search for 'product' using the search function.",
            height=100
        )
    else:
        task = st.text_area(
            "Task",
            value="",
            placeholder="Enter your task here...",
            height=100
        )
    
    # Run button
    col1, col2 = st.columns([3, 1])
    with col2:
        run_button = st.button("🚀 Run Task", use_container_width=True, type="primary")
    
    if run_button:
        if not task.strip():
            st.error("Please enter a task")
        else:
            with st.spinner("Running agent..."):
                try:
                    st.session_state.screenshots = []
                    result = st.session_state.agent.run(task + helium_instructions)
                    
                    # Display results
                    st.subheader("📊 Results")
                    st.markdown("### Agent Output")
                    st.write(result)
                    
                    # Display screenshots
                    if st.session_state.screenshots:
                        st.markdown("### 📸 Screenshots")
                        cols = st.columns(min(3, len(st.session_state.screenshots)))
                        for idx, img in enumerate(st.session_state.screenshots):
                            with cols[idx % len(cols)]:
                                st.image(img, caption=f"Step {idx + 1}")
                    
                except Exception as e:
                    st.error(f"❌ Task failed: {str(e)}")
                    import traceback
                    with st.expander("Error Details"):
                        st.code(traceback.format_exc())

# Footer
st.divider()
st.markdown(
    """
    <div style='text-align: center; color: gray; padding: 20px;'>
    🤖 Web Browser Agent powered by SmoLAgents | vLLM | Streamlit
    </div>
    """,
    unsafe_allow_html=True
)
