from flask import Flask, request, jsonify, redirect, url_for, render_template
from datetime import datetime

# 初始化 Flask 应用，指定模板文件夹
app = Flask(__name__, template_folder='../templates')

# 内存存储待办事项（替代数据库）
# 数据结构：{id: {title: 标题, completed: 是否完成, create_time: 创建时间}}
todos = {}
# 用于生成待办ID的计数器
todo_id_counter = 1

# ---------------------- 路由定义 ----------------------
# 0. 根URL处理（GET请求）
@app.route('/', methods=['GET'])
def home():
    # 检查是否有特定操作参数
    toggle_id = request.args.get('toggle', type=int)
    delete_id = request.args.get('delete', type=int)
    
    if toggle_id is not None and toggle_id in todos:
        todos[toggle_id]['completed'] = not todos[toggle_id]['completed']
        return redirect(url_for('home'))
    elif delete_id is not None and delete_id in todos:
        del todos[delete_id]
        return redirect(url_for('home'))
    
    # 如果没有特定操作，返回主页
    return render_template('index.html', todos=todos)

# 1. 获取所有待办事项（GET请求）
@app.route('/todos', methods=['GET'])
def get_all_todos():
    # 将字典转换为列表（更易前端解析）
    todo_list = [{"id": tid, **todo} for tid, todo in todos.items()]
    return jsonify({
        "code": 200,
        "msg": "获取成功",
        "data": todo_list
    })

# 2. 添加新待办（POST请求）
@app.route('/todos', methods=['POST'])
def add_todo():
    global todo_id_counter
    # 获取前端传入的JSON数据（要求包含title字段）
    req_data = request.get_json()
    if not req_data or not req_data.get('title'):
        return jsonify({"code": 400, "msg": "标题不能为空"}), 400

    # 构造待办数据
    new_todo = {
        "title": req_data['title'],
        "completed": req_data.get('completed', False),  # 默认未完成
        "create_time": datetime.now().strftime('%Y-%m-%d %H:%M:%S')  # 使用本地时间格式
    }
    # 存入内存字典
    todos[todo_id_counter] = new_todo
    # 计数器自增（保证ID唯一）
    current_id = todo_id_counter
    todo_id_counter += 1

    return jsonify({
        "code": 201,
        "msg": "添加成功",
        "data": {"id": current_id, **new_todo}
    }), 201

# 3. 修改待办状态（PUT请求）
@app.route('/todos/<int:todo_id>', methods=['PUT'])
def update_todo(todo_id):
    if todo_id not in todos:
        return jsonify({"code": 404, "msg": "待办不存在"}), 404

    req_data = request.get_json()
    # 仅允许修改标题或完成状态
    if 'title' in req_data:
        todos[todo_id]['title'] = req_data['title']
    if 'completed' in req_data:
        todos[todo_id]['completed'] = req_data['completed']

    return jsonify({
        "code": 200,
        "msg": "修改成功",
        "data": {"id": todo_id, **todos[todo_id]}
    })

# 4. 删除待办（DELETE请求）
@app.route('/todos/<int:todo_id>', methods=['DELETE'])
def delete_todo(todo_id):
    if todo_id not in todos:
        return jsonify({"code": 404, "msg": "待办不存在"}), 404

    # 从内存中删除
    del todos[todo_id]
    return jsonify({"code": 200, "msg": "删除成功"}), 200

# 5. 查询单个待办（GET请求）
@app.route('/todos/<int:todo_id>', methods=['GET'])
def get_single_todo(todo_id):
    if todo_id not in todos:
        return jsonify({"code": 404, "msg": "待办不存在"}), 404

    return jsonify({
        "code": 200,
        "msg": "获取成功",
        "data": {"id": todo_id, **todos[todo_id]}
    })

# 9. 显示单个待办事项详情页面
@app.route('/todos/<int:todo_id>/detail', methods=['GET'])
def todo_detail(todo_id):
    if todo_id not in todos:
        return "待办事项不存在", 404
    # 将 todo_id 和 todo 数据一起传递给模板
    todo_data = {"id": todo_id, **todos[todo_id]}
    return render_template('todo_detail.html', todo=todo_data, todo_id=todo_id)

# 10. API文档页面
@app.route('/docs', methods=['GET'])
def api_docs():
    return render_template('api_docs.html')

# 6. 添加新待办（通过表单提交）
@app.route('/', methods=['POST'])
def add_todo_form():
    global todo_id_counter
    # 获取前端传入的表单数据（要求包含title字段）
    title = request.form.get('new_todo')
    if not title:
        return redirect(url_for('home'))

    # 构造待办数据
    new_todo = {
        "title": title,
        "completed": False,  # 默认未完成
        "create_time": datetime.now().strftime('%Y-%m-%d %H:%M:%S')  # 使用本地时间格式
    }
    # 存入内存字典
    todos[todo_id_counter] = new_todo
    # 计数器自增（保证ID唯一）
    todo_id_counter += 1

    return redirect(url_for('home'))

# 注意：切换和删除功能已经在 home() 函数中处理，无需重复定义

# 启动应用
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8000)