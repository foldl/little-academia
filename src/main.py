try:
    import streamlit as st
except:
    print(f"`streamlit` is required. use `pip install streamlit` to install it.")

import sys, os, json, uuid
from pathlib import Path
import chatllm

APP_NAME = "ChatLLM • 小学究"

class AttributeDict(dict):
    def __getattr__(self, key):
        return self.__getitem__(key) if key in self else None

    __setattr__ = dict.__setitem__

def pre_run():
    if 'uuid' not in st.session_state:
        st.session_state['uuid'] = str(uuid.uuid4())

    if not hasattr(st, 'state'):
        obj = AttributeDict({})
        obj.uuid = st.session_state['uuid']
        st.state = obj

        args = sys.argv[1:]
        obj.state_file = Path(args[0]) if len(args) >= 1 else Path(os.curdir) / 'data' / 'state.json'
        working_dir = obj.state_file.parent
        if not working_dir.exists():
            os.makedirs(working_dir)

        args = args[1:] if len(args) >= 2 else []
        if len(args) == 0:
            args.append(os.getenv('CHATLLM_ACADEMIA_MODEL', ':qwen3-coder'))

        llm_args = ['--max-length', '8000', '--batch-size', '400', '-ngl', 'all', '+detect_thoughts', '-m'] + args
        obj.llm = chatllm.ChatLLM(chatllm.LibChatLLM(), llm_args, auto_start=False)
        obj.streamer = chatllm.ChatLLMStreamer(obj.llm)
        obj.streamer.emit_thoughts = False

        if obj.state_file.exists():
            with open(obj.state_file, 'r', encoding='utf-8') as f:
                obj.state = AttributeDict(json.load(f))
        else:
            obj.state = AttributeDict({})

    if st.session_state['uuid'] != st.state.uuid:
        return None

    if 'state' not in st.session_state:
        st.state.streamer.abort()
        st.session_state['state'] = st.state

    return st.session_state['state']

def save(obj: AttributeDict, rerun = True):
    with open(obj.state_file, 'w', encoding='utf-8') as f:
        json.dump(obj.state, f, indent=4, ensure_ascii=False)
    if rerun:
        st.rerun()

@st.dialog("请稍等", dismissible=False)
def do_spinner_dialog(msg: str, func) -> None:
    if not st.spinner_dialog_visible: return
    with st.spinner(msg, show_time=True):
        st.spinner_dialog_visible = False
        try:
            func()
        except:
            pass
    st.rerun()

def spinner_dialog(msg: str, func) -> None:
    st.spinner_dialog_visible = True
    do_spinner_dialog(msg, func)

def run_llm(obj, func) -> str:
    with st.empty():
        for x in func():
            lines = obj.streamer.acc.splitlines()
            if len(lines) > 0:
                st.text(lines[-1])
    acc: str = obj.streamer.acc
    return acc.strip()

def extract_basic_info(obj):
    prompt = f'从下面的自我介绍中提取名字(name)、要学习的编程语言(language)、想要达到的学习目标(target)，以 json 格式输出。\n\n{obj.state.profile}'
    fields = ['name', 'language', 'target']
    def run():
        for i in range(3):
            response: str = obj.streamer.call(prompt)
            o = extract_json(response)
            try:
                if not test_obj(o, fields):
                    continue
                if o['name'] == '':
                    st.toast('你叫什么名字？', icon="❓")
                elif o['language'] == '':
                    st.toast('你想学什么语言？', icon="❓")
                elif o['target'] == '':
                    st.toast('你想达到什么目标？', icon="❓")
                else:
                    obj.state.basic_info = o
                    save(obj, rerun=False)
                break
            except:
                pass

    spinner_dialog("让我看一看 ...", run)

def create_profile(obj: AttributeDict):
    st.header("让我们开始吧", divider=True)
    all_languages = ["Python", "C++", "C", "Java", "C#", "JavaScript", "Visual Basic", "Go", "Lisp", "Swift", "Julia", "Lua"]
    selection = st.pills(f"小学究能教你 :rocket::rocket: :rainbow[**300**] :rocket::rocket: 多种编程语言，下面 {len(all_languages)} 种比较常见的编程语言。只要你想学，哪种都可以。", all_languages, selection_mode="single", default='Python')
    st.caption("请先介绍一下你自己，想学什么语言，想入门还是更深入，等等。")
    user_intro = st.text_area(
        "自我介绍:",
        obj.profile_ai, height=300
    )

    left, middle = st.columns(2)
    if left.button(":sparkles: 给我灵感", width="stretch", help='让 AI 帮忙写一段自我介绍。'):
        obj.profile = ''
        obj.streamer.restart()
        def run():
            prompt = f'一名叫克劳德的小朋友想要学习编程，现在老师要求他做自我介绍，说明想学 {selection} 语言，想入门还是更深入，等等。帮他写一份简单的自我介绍。注意：直接输出介绍。'
            obj.profile_ai = run_llm(obj, lambda: obj.streamer.chat(prompt))
        spinner_dialog("...", run)

    if middle.button("好了", icon="😃", width="stretch", type='primary'):
        if isinstance(user_intro, str) and (len(user_intro) > 0):
            obj.state.profile = user_intro
            extract_basic_info(obj)
        else:
            st.toast('一定要先自我介绍哦。', icon="🚨")

    with st.expander("注意事项"):
        st.write('''
* 内容由大语言模型生成，请注意甄别。
* 生成的题目可能存在多个正确选项，请使用“讲一讲”按钮分析、解答。
        ''')

def extract_json(s: str, tag_start: str='{', tag_end: str='}') -> dict:
    start = s.find(tag_start)
    end   = s.rfind(tag_end)
    t     = s[start:end+1]
    try:
        return json.loads(t)
    except:
        return None

def test_obj(o: dict, keys) -> bool:
    if not isinstance(o, dict): return False
    for kc in keys:
        if isinstance(kc, str):
            k, cls = kc, str
        else:
            k, cls = kc
        if not (k in o): return False
        if not isinstance(o[k], cls): return False
    return True

def test_obj_list(l: list, keys) -> bool:
    if not isinstance(l, list): return False
    for o in l:
        if not test_obj(o, keys): return False
    return True

def make_plan(obj):
    o = obj.state.basic_info
    st.header(f":rainbow[{o['name']}]，你好。", divider=True)
    prompt = '你是一名经验丰富的编程语言教师，现在要为一名小学生量身定制学习计划，总课时 15 节。输出 json 格式: {"plan": [{"title": ..., "items": ["...", ...]}, ...]}。小学生信息\n\n' + f'{json.dumps(o, indent=4, ensure_ascii=False)}'

    def run():
        while True:
            obj.streamer.restart()
            response: str = run_llm(obj, lambda: obj.streamer.chat(prompt))
            o = extract_json(response)
            try:
                if not ('plan' in o):
                    st.warning('格式错误。重新尝试。')
                    continue
                plan = o['plan']
                if len(plan) < 3:
                    st.warning('内容太少了，重新尝试。')
                    continue
                flag = test_obj_list(plan, [('title', str), ('items', list)])
                if not flag:
                    st.warning('内容格式错误。重新尝试。')
                    continue

                obj.state.plan = plan
                obj.state.content = []
                obj.state.progress = []
                obj.state.current_lesson = 0
                break
            except:
                pass
        save(obj)

    spinner_dialog("量身定制学习计划 ...", run)

def epilog(obj: AttributeDict):
    o = obj.state.basic_info
    st.header(f":rainbow[{o['name']}，太棒了！你学完了整个课程.]")
    prompt = f"""我完了编程课程，请写一首诗送给我，表扬取得的成绩，并鼓励我继续努力。直接输出诗。

# 我的信息

{json.dumps(o, indent=4, ensure_ascii=False)}

# 课程内容（json 格式）

{json.dumps(obj.state.plan, indent=4, ensure_ascii=False)}
"""

    if obj.state.epilog is not None:
        st.markdown(obj.state.epilog)
        c1, c2 = st.columns(2)
        with c1:
            if st.button('我要复习', width="stretch", type='primary'):
                obj.revision = True
                st.rerun()
        with c2:
            if st.button('重新学习', width="stretch", type='secondary'):
                obj.state.progress = []
                obj.state.current_lesson = 0
                save(obj)
        return

    def run():
        obj.streamer.restart()
        obj.state.epilog = st.write_stream(obj.streamer.chat(prompt))
        save(obj, rerun=False)

    spinner_dialog("送你一首小诗 ...", run)

def prepare_one_excise(obj: AttributeDict, lesson: int) -> list:
    prompt = f'''你是一名经验丰富的编程语言教师，现在要根据讲义出几道选择题做练习。只以 json 格式输出:[{{"problem": "...", "choices": ["...", ...], "answer": "A|B|C|D"}}]。

# 小学生信息

{json.dumps(obj.state.basic_info, indent=4, ensure_ascii=False)}

# 讲义

{json.dumps(obj.state.content[lesson], indent=4, ensure_ascii=False)}

'''
    while True:
        obj.streamer.restart()
        response = run_llm(obj, lambda: obj.streamer.chat(prompt))
        l = extract_json(response, '[', ']')
        if not test_obj_list(l, ['problem', 'answer', ('choices', list)]): continue
        return l

def prepare_one_lesson(obj: AttributeDict, lesson: int) -> str:
    obj.one_lesson = None

    prompt = f'''你是一名经验丰富的编程语言教师，现在要为生成一节的学习讲义，以 markdown 格式输出。不要生成练习题。

# 小学生信息

{json.dumps(obj.state.basic_info, indent=4, ensure_ascii=False)}

# 本节课的标题和内容（第 {lesson + 1} 课）

{json.dumps(obj.state.plan[lesson], indent=4, ensure_ascii=False)}

'''

    if lesson >= 1:
        prompt += f'''
# 上一课的标题和内容（供参考）

{json.dumps(obj.state.plan[lesson - 1], indent=4, ensure_ascii=False)}
'''

    if lesson < len(obj.state.plan) - 1:
        prompt += f'''
# 下一课的标题和内容（供参考）

{json.dumps(obj.state.plan[lesson + 1], indent=4, ensure_ascii=False)}
'''

    obj.streamer.restart()
    return run_llm(obj, lambda: obj.streamer.chat(prompt))

def prepare_content(obj: AttributeDict, lesson: int):
    def run():
        lesson = prepare_one_lesson(obj, len(obj.state.content))
        obj.state.content.append(lesson)
        save(obj, rerun=False)

    while len(obj.state.content) <= lesson:
        spinner_dialog("准备学习内容 ...", run)

def prepare_excise(obj: AttributeDict, lesson: int):
    def run():
        excise = prepare_one_excise(obj, len(obj.state.excises))
        obj.state.excises.append(excise)
        save(obj, rerun=False)

    while len(obj.state.excises) <= lesson:
        spinner_dialog("准备课后练习 ...", run)

@st.dialog("讲题", dismissible=False)
def explain(obj, problem: str, choices: list):
    choices = '\n'.join(['- ' + x for x in choices])
    prompt = f'''你是一名经验丰富的编程语言助教，现在要为一位小学生讲解问题。只讲解这个问题。

# 小学生的信息

{json.dumps(obj.state.basic_info, indent=4, ensure_ascii=False)}

# 问题

## {problem}

{choices}
'''
    if obj.show_dialog:
        obj.show_dialog = False
        obj.streamer.restart()
        with st.spinner("我们来分析一下 ...", show_time=True):
            st.write_stream(obj.streamer.chat(prompt))
    if st.button("明白了"):
        st.rerun()

def do_excise(obj, lesson: int):
    if obj.state.excises is None: obj.state.excises = []
    if len(obj.state.excises) <= lesson:
        prepare_excise(obj, lesson)
        st.rerun()
        return
    problems = obj.state.excises[lesson]
    progress = obj.state.progress[lesson]
    if 'next_problem' not in progress: progress['next_problem'] = 0
    next = progress['next_problem']
    if next >= len(problems):
        progress['excise'] = True
        save(obj)
        return

    o = problems[next]
    choices = o['choices']
    answer  = o['answer']
    if len(answer) > 1: answer = answer[0]

    if (len(choices) <= 1) or (len(choices) > 4):
        progress['next_problem'] += 1
        st.rerun()

    tags = ['A', 'B', 'C', 'D']
    for i in range(len(choices)):
        s: str = choices[i]
        if s.startswith(tags[i] + '. '):
            choices[i] = s[3:]

    items = ['. '.join(a) for a in zip(['A', 'B', 'C', 'D'], o['choices'])]

    question: str = o['problem']
    if '\n' in question:
        i = question.find('\n')
        st.subheader(question[:i])
        question = question[i+1:].strip()
        if question.startswith('```'):
            st.write(question)
        else:
            st.code(question)
    else:
        st.subheader(question)
    for i in range(len(choices)):
        t, c = st.columns([1,10], vertical_alignment='center')
        with t:
            st.subheader(tags[i])
        with c:
            s = choices[i]
            if ('\n' in s) and (not ('```' in s)):
                st.code(s)
            else:
                st.write(s)

    r = st.radio(o['problem'], tags, index=None, horizontal=True, label_visibility='hidden')
    if r == answer:
        st.balloons()
        if  st.button('下一题'):
            progress['next_problem'] += 1
            st.rerun()
    elif isinstance(r, str):
        if st.button('讲一讲'):
            progress['next_problem'] += 1
            # streamlit is buggy
            obj.show_dialog = True
            explain(obj, o['problem'], items)

def q_and_a(obj: AttributeDict):
    o = obj.state.basic_info
    sys_prompt = '你是一名经验丰富的编程语言教师，一对一教学生编程。当学生推出与课程无关的问题时，拒绝回答，并且批评他。小学生信息\n\n' + f'{json.dumps(o, indent=4, ensure_ascii=False)}'
    obj.streamer.restart(sys_prompt)

    if "messages" not in st.session_state:
        st.session_state.messages = []

    if st.button('没有问题了'):
        obj.chat_mode = False
        st.rerun()

    # Display chat messages from history on app rerun
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            if message["content"] != []:
                st.markdown(message["content"])

    if prompt := st.chat_input("输入你的问题"):

        with st.chat_message("user"):
            st.markdown(prompt)

        st.session_state.messages.append({"role": "user", "content": prompt})

        with st.chat_message("assistant"):
            response = st.write_stream(obj.streamer.chat(prompt))

        st.session_state.messages.append({"role": "assistant", "content": response})
        st.rerun()

def study(obj: AttributeDict):
    lesson = obj.state.current_lesson
    if len(obj.state.content) <= lesson:
        prepare_content(obj, lesson)
        st.rerun()
        return

    while len(obj.state.progress) <= lesson:
        obj.state.progress.append(AttributeDict({'lecture': False, 'excise': False, 'score': 0}))
    progress = obj.state.progress[lesson]

    st.caption(f"{obj.state.basic_info['name']}, 现在我们来学习第 {lesson + 1} 课。")
    st.divider()

    if not progress['lecture']:
        st.write(obj.state.content[lesson])
        if st.button('学会了', type='primary'):
            progress['lecture'] = True
            save(obj)
        return

    if not progress['excise']:
        do_excise(obj, lesson)
        return

    st.markdown(":rainbow[太棒了，本节课学完了]。接下来 ...")
    if st.button('我有问题'):
        obj.chat_mode = True
        st.session_state.messages = []
        st.rerun()
    if st.button('学习下一课', type='primary'):
        obj.state.current_lesson = lesson + 1
        save(obj)

def revision(obj: AttributeDict):
    captions = []
    for i in range(len(obj.state.content)):
        captions.append(f"{i + 1}. " + obj.state.plan[i]['title'])
    option = st.selectbox(
        "复习哪一节课?",
        tuple(captions),
    )
    if isinstance(option, str):
        i = int(option[:option.find('.')])
        st.markdown(obj.state.content[i - 1])

def run(obj: AttributeDict):
    st.title(APP_NAME)
    if obj.revision:
        revision(obj)
        return

    if obj.chat_mode:
        q_and_a(obj)
        return

    if obj.state.basic_info is None:
        create_profile(obj)
        return
    if obj.state.plan is None:
        make_plan(obj)
        return
    if obj.state.current_lesson >= len(obj.state.plan):
        epilog(obj)
        return
    study(obj)

st.set_page_config(
    page_title=APP_NAME,
    page_icon="🧊",
    #layout="wide",
)

state = pre_run()
if state is None:
    st.warning(f"应用已打开。请不要在多个窗口同时打开。当前窗口确实是唯一窗口吗？")
    if st.button("确认"):
        st.session_state['uuid'] = st.state.uuid
        st.rerun()
else:
    run(state)