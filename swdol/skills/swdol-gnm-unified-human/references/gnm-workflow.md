# 官方资料、接口范围和操作顺序

- [官方 Body Preview](https://google.github.io/GNM/body/)：统一人体完整拓扑，当前无训练姿态纠正。
- [官方 Body 参数/UV/骨架](https://github.com/google/GNM/blob/main/gnm/shape/README_BODY.md)：37105点、74000三角、352身份、383表情、64控制与24辅助、7 UDIM；旋转骨本地轴角。
- [官方 Head](https://github.com/google/GNM/blob/main/gnm/shape/README_HEAD.md)：独立头部身份/表情及拓扑。
- [官方 Prediction](https://github.com/google/GNM/blob/main/gnm/prediction/README.md)：GLR地标、GMR初值、Fitter重投影与约束。Body Preview不等于全身照片重建。
- [官方权重](https://huggingface.co/google/gnm-v4) Apache 2.0。隔离Python3.12+并固定实际源码版本/权重校验；公开文档不包含内部服务地址、访问凭据、项目源图。

## 参数化接口
已实证的建模方式：先生成零关节旋转A-pose，或在独立Body参数空间单独拟合骨长、形体。Head照片拟合后保留其真实身份/表达；表达空间相同，但身份不可直接迁移。服务型MCP若提供body_generate/body_edit/photo_to_3d等入口，应实际读取tools/list/参数合同，禁止根据名称猜功能。先核资源/队列，只下载本轮授权的实际产物；文件大小、SHA和原生GLB重开均需核验。所谓“上举+屈肘”自然语言参数预设也可能产生反常腕姿，必须以真实动作图和碰撞证据审查。

## 顺序
1. 实际参考图、正/侧/背剪影及骨长。按中性统一Body创建制作母模。
2. Head模型的真实拓扑图同构→刚性统一尺度→受约束身份拟合→可见脸准确固定→颈部谐和连续。原生表情和隐藏口腔接触问题独立校正。
3. 实际标定参考摄像机、源头部UV高清分区、眼球、衣片及发际线纹理真实投影，过滤皮肤/背景，保持实际几何。
4. 语义约束端点QEM，保护头脸原点/三角、UV与材质接缝。读取最终GLB POSITION而非预估。
5. 原生88骨含辅助扭转，完整权重（实际最多6影响），全网格反解装配默认姿态。独立读取导出的真实矩阵、逆绑定、skin权重与动画关键帧。
6. 动态优先真实身体，检查肘膝压缩与体积；真实椅与脚；再物理布料和动靴。仅技术分层通过不能冒充用户美术或完整游戏验收。
