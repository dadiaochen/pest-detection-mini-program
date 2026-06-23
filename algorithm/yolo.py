# # -------------------------------------#
# #       创建YOLO类
# # -------------------------------------#
# # import os

# # import numpy as np
# # import torch
# # import torch.nn as nn

# # from utils.utils import DecodeBox, non_max_suppression
# import colorsys
# import os
# import time

# import numpy as np
# import torch
# import torch.nn as nn
# import cv2
# from PIL import ImageDraw, ImageFont, Image

# # from nets.yolo import YoloBody
# from utils.utils import (cvtColor, get_anchors, get_classes, preprocess_input,
#                          resize_image, show_config, non_max_suppression)
# from utils.utils_bbox import DecodeBox, DecodeBoxNP

# # ---------------------------------------------------#
# #   使用自己训练好的模型预测需要修改2个参数
# #   model_path和classes_path都需要修改！
# #   如果出现shape不匹配，一定要注意
# #   训练时的model_path和classes_path参数的修改
# # ---------------------------------------------------#
# class YOLO(object):
#     _defaults = {
#         "model_path": 'logs/new/effnetv2s_nose_dhead_modify/Epoch200-Total_Loss0.0030.pth',
#         "anchors_path": 'model_data/yolo_anchors.txt',
#         "classes_path": 'model_data/pests_classes.txt',
#         "confidence": 0.5,
#         "iou": 0.3,
#         "cuda": True,
#         "backbone": 'effnetv2s_nose_dhead',
#         "input_shape":[640,640],
#         "letterbox_image"   : False,
#     }

#     @classmethod
#     def get_defaults(cls, n):
#         if n in cls._defaults:
#             return cls._defaults[n]
#         else:
#             return "Unrecognized attribute name '" + n + "'"

#     # ---------------------------------------------------#
#     #   初始化YOLO
#     # ---------------------------------------------------#
#     def __init__(self, **kwargs):
#         self.__dict__.update(self._defaults)
#         if 'model_path' in kwargs:
#             self.model_path = kwargs['model_path']
#         if 'confidence' in kwargs:
#             self.confidence = kwargs['confidence']
#         if 'iou' in kwargs:
#             self.iou = kwargs['iou']
#         if 'backbone' in kwargs:
#             self.backbone = kwargs['backbone']
#         self.class_names = self._get_class()
#         self.anchors = self._get_anchors()
#         self.generate()

#     # ---------------------------------------------------#
#     #   获得所有的分类
#     # ---------------------------------------------------#
#     def _get_class(self):
#         classes_path = os.path.expanduser(self.classes_path)
#         with open(classes_path) as f:
#             class_names = f.readlines()
#         class_names = [c.strip() for c in class_names]
#         return class_names

#     # ---------------------------------------------------#
#     #   获得所有的先验框
#     # ---------------------------------------------------#
#     def _get_anchors(self):
#         anchors_path = os.path.expanduser(self.anchors_path)
#         with open(anchors_path) as f:
#             anchors = f.readline()
#         anchors = [float(x) for x in anchors.split(',')]
#         return np.array(anchors).reshape([-1, 3, 2])[::-1, :, :]

#     # ---------------------------------------------------#
#     #   生成模型
#     # ---------------------------------------------------#
#     def generate(self):
#         # ---------------------------------------------------#
#         #   建立yolo模型
#         # ---------------------------------------------------#
#         if self.backbone == 'darknet53':
#             from nets.yolo4_darknet53 import YoloBody
#             self.net = YoloBody(len(self.anchors[0]), len(self.class_names)).eval()
#         elif self.backbone == 'effnetv2s':
#             from nets.yolo4_effnetv2s import YoloBody
#             self.net = YoloBody(len(self.anchors[0]), len(self.class_names)).eval()
#         elif self.backbone == 'effnetv2m':
#             from nets.yolo4_effnetv2m import YoloBody
#             self.net = YoloBody(len(self.anchors[0]), len(self.class_names)).eval()
#         elif self.backbone == 'effnetv2l':
#             from nets.yolo4_effnetv2l import YoloBody
#             self.net = YoloBody(len(self.anchors[0]), len(self.class_names)).eval()
#         elif self.backbone == 'effnetv2s_cbam':
#             from nets.yolo4_effnetv2s_cbam import YoloBody
#             self.net = YoloBody(len(self.anchors[0]), len(self.class_names)).eval()
#         elif self.backbone == 'effnetv2s_bam':
#             from nets.yolo4_effnetv2s_bam import YoloBody
#             self.net = YoloBody(len(self.anchors[0]), len(self.class_names)).eval()
#         elif self.backbone == 'effnetv2s_ca':
#             from nets.yolo4_effnetv2s_ca import YoloBody
#             self.net = YoloBody(len(self.anchors[0]), len(self.class_names)).eval()
#         elif self.backbone == 'effnetv2s_nose':
#             from nets.yolo4_effnetv2s_nose import YoloBody
#             self.net = YoloBody(len(self.anchors[0]), len(self.class_names)).eval()
#         elif self.backbone == 'effnetv2s_nose_dhead':
#             from nets.yolo4_effnetv2s_nose_dhead import YoloBody
#             self.net = YoloBody(len(self.anchors[0]), len(self.class_names)).eval()

#         # ---------------------------------------------------#
#         #   载入yolov4模型的权重
#         # ---------------------------------------------------#
#         print('Loading weights into state dict...')
#         device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
#         state_dict = torch.load(self.model_path, map_location=device)
#         self.net.load_state_dict(state_dict)
#         print('Finished!')

#         if self.cuda:
#             self.net = nn.DataParallel(self.net)
#             self.net = self.net.cuda()

#         print('{} model, anchors, and classes loaded.'.format(self.model_path))

#     # ---------------------------------------------------#
#     #   检测图片
#     # ---------------------------------------------------#
#     def detect_image(self, image):
#         # ---------------------------------------------------------#
#         #   在这里将图像转换成RGB图像，防止灰度图在预测时报错。
#         # ---------------------------------------------------------#
#         image = image.convert('RGB')

#         iw, ih = image.size
#         # ---------------------------------------------------------#
#         #   尺寸调整舍入到最接近的16的倍数。
#         # ---------------------------------------------------------#
#         fw = 32 + 16 * 2 * round((iw - 32) / 16 / 2)
#         fh = 32 + 16 * 2 * round((ih - 32) / 16 / 2)

#         image = image.resize((fw, fh))

#         yolo_decodes = []
#         for i in range(3):
#             yolo_decodes.append(DecodeBox(self.anchors[i], len(self.class_names), (fw, fh)))
#         # ---------------------------------------------------------#
#         #   将调整后的图像转换成NumPy数组，并将像素值缩放到0到1之间，然后重新排列数组的维度
#         # ---------------------------------------------------------#
#         photo = np.array(image, dtype=np.float32) / 255.0
#         photo = np.transpose(photo, (2, 0, 1))
#         # ---------------------------------------------------------#
#         #   添加上batch_size维度
#         # ---------------------------------------------------------#
#         images = [photo]

#         with torch.no_grad():
#             images = torch.from_numpy(np.asarray(images))
#             if self.cuda:
#                 images = images.cuda()

#             # ---------------------------------------------------------#
#             #   将图像输入网络当中进行预测！
#             # ---------------------------------------------------------#
#             outputs = self.net(images)
#             output_list = []
#             for i in range(3):
#                 output_list.append(yolo_decodes[i](outputs[i]))

#             # ---------------------------------------------------------#
#             #   将预测框进行堆叠，然后进行非极大抑制
#             # ---------------------------------------------------------#
#             output = torch.cat(output_list, 1)
#             batch_detections = non_max_suppression(output, len(self.class_names),
#                                                    conf_thres=self.confidence,
#                                                    nms_thres=self.iou)

#             # ---------------------------------------------------------#
#             #   如果没有检测出物体，返回原图
#             # ---------------------------------------------------------#
#             try:
#                 batch_detections = batch_detections[0].cpu().numpy()
#             except:
#                 return []

#             # ---------------------------------------------------------#
#             #   对预测框进行得分筛选
#             # ---------------------------------------------------------#
#             top_index = batch_detections[:, 4] * batch_detections[:, 5] > self.confidence
#             top_conf = batch_detections[top_index, 4] * batch_detections[top_index, 5]
#             top_label = np.array(batch_detections[top_index, -1], np.int32)
#             top_bboxes = np.array(batch_detections[top_index, :4])
#             top_xmin, top_ymin, top_xmax, top_ymax = np.expand_dims(top_bboxes[:, 0], -1), np.expand_dims(
#                 top_bboxes[:, 1], -1), np.expand_dims(top_bboxes[:, 2], -1), np.expand_dims(top_bboxes[:, 3], -1)

#             top_xmin = top_xmin / fw * iw
#             top_ymin = top_ymin / fh * ih
#             top_xmax = top_xmax / fw * iw
#             top_ymax = top_ymax / fh * ih
#             boxes = np.concatenate([top_ymin, top_xmin, top_ymax, top_xmax], axis=-1)

#         res = []
#         for i, c in enumerate(top_label):
#             predicted_class = self.class_names[c]
#             score = top_conf[i]

#             top, left, bottom, right = boxes[i]
#             top = top - 5
#             left = left - 5
#             bottom = bottom + 5
#             right = right + 5

#             top = max(0, np.floor(top + 0.5).astype('int32'))
#             left = max(0, np.floor(left + 0.5).astype('int32'))
#             bottom = min(np.shape(image)[0], np.floor(bottom + 0.5).astype('int32'))
#             right = min(np.shape(image)[1], np.floor(right + 0.5).astype('int32'))

#             # 画框框
#             res.append((left, top, right, bottom, score, predicted_class))

#         return res
    
#     def get_FPS(self, image, test_interval):
#         image_shape = np.array(np.shape(image)[0:2])
#         #---------------------------------------------------------#
#         #   在这里将图像转换成RGB图像，防止灰度图在预测时报错。
#         #   代码仅仅支持RGB图像的预测，所有其它类型的图像都会转化成RGB
#         #---------------------------------------------------------#
#         image       = cvtColor(image)
#         #---------------------------------------------------------#
#         #   给图像增加灰条，实现不失真的resize
#         #   也可以直接resize进行识别
#         #---------------------------------------------------------#
#         image_data  = resize_image(image, (self.input_shape[1],self.input_shape[0]), self.letterbox_image)
#         #---------------------------------------------------------#
#         #   添加上batch_size维度
#         #---------------------------------------------------------#
#         image_data  = np.expand_dims(np.transpose(preprocess_input(np.array(image_data, dtype='float32')), (2, 0, 1)), 0)

#         with torch.no_grad():
#             images = torch.from_numpy(image_data)
#             if self.cuda:
#                 images = images.cuda()
#             #---------------------------------------------------------#
#             #   将图像输入网络当中进行预测！
#             #---------------------------------------------------------#
#             outputs = self.net(images)
#             # outputs = self.bbox_util.decode_box(outputs)
#             #---------------------------------------------------------#
#             #   将预测框进行堆叠，然后进行非极大抑制
#             #---------------------------------------------------------#
#             results = non_max_suppression(torch.cat(outputs, 1), self.num_classes, self.input_shape, 
#                         image_shape, self.letterbox_image, conf_thres=self.confidence, nms_thres=self.nms_iou)
                                                    
#         t1 = time.time()
#         for _ in range(test_interval):
#             with torch.no_grad():
#                 #---------------------------------------------------------#
#                 #   将图像输入网络当中进行预测！
#                 #---------------------------------------------------------#
#                 outputs = self.net(images)
#                 # outputs = self.bbox_util.decode_box(outputs)
#                 #---------------------------------------------------------#
#                 #   将预测框进行堆叠，然后进行非极大抑制
#                 #---------------------------------------------------------#
#                 results = non_max_suppression(torch.cat(outputs, 1), self.num_classes, self.input_shape, 
#                             image_shape, self.letterbox_image, conf_thres=self.confidence, nms_thres=self.nms_iou)
                            
#         t2 = time.time()
#         tact_time = (t2 - t1) / test_interval
#         return tact_time

#     def detect_heatmap(self, image, heatmap_save_path):
#         import cv2
#         import matplotlib.pyplot as plt
#         def sigmoid(x):
#             y = 1.0 / (1.0 + np.exp(-x))
#             return y
#         #---------------------------------------------------------#
#         #   在这里将图像转换成RGB图像，防止灰度图在预测时报错。
#         #   代码仅仅支持RGB图像的预测，所有其它类型的图像都会转化成RGB
#         #---------------------------------------------------------#
#         image       = cvtColor(image)
#         #---------------------------------------------------------#
#         #   给图像增加灰条，实现不失真的resize
#         #   也可以直接resize进行识别
#         #---------------------------------------------------------#
#         image_data  = resize_image(image, (self.input_shape[1],self.input_shape[0]), self.letterbox_image)
#         #---------------------------------------------------------#
#         #   添加上batch_size维度
#         #---------------------------------------------------------#
#         image_data  = np.expand_dims(np.transpose(preprocess_input(np.array(image_data, dtype='float32')), (2, 0, 1)), 0)

#         with torch.no_grad():
#             images = torch.from_numpy(image_data)
#             if self.cuda:
#                 images = images.cuda()
#             #---------------------------------------------------------#
#             #   将图像输入网络当中进行预测！
#             #---------------------------------------------------------#
#             outputs = self.net(images)
        
#         plt.imshow(image, alpha=1)
#         plt.axis('off')
#         mask    = np.zeros((image.size[1], image.size[0]))
#         for sub_output in outputs:
#             sub_output = sub_output.cpu().numpy()
#             b, c, h, w = np.shape(sub_output)
#             sub_output = np.transpose(np.reshape(sub_output, [b, 3, -1, h, w]), [0, 3, 4, 1, 2])[0]
#             score      = np.max(sigmoid(sub_output[..., 4]), -1)
#             score      = cv2.resize(score, (image.size[0], image.size[1]))
#             normed_score    = (score * 255).astype('uint8')
#             mask            = np.maximum(mask, normed_score)
            
#         plt.imshow(mask, alpha=0.5, interpolation='nearest', cmap="jet")

#         plt.axis('off')
#         plt.subplots_adjust(top=1, bottom=0, right=1,  left=0, hspace=0, wspace=0)
#         plt.margins(0, 0)
#         plt.savefig(heatmap_save_path, dpi=200, bbox_inches='tight', pad_inches = -0.1)
#         print("Save to the " + heatmap_save_path)
#         plt.show()

#     def convert_to_onnx(self, simplify, model_path):
#         import onnx
#         self.generate(onnx=True)

#         im                  = torch.zeros(1, 3, *self.input_shape).to('cpu')  # image size(1, 3, 512, 512) BCHW
#         input_layer_names   = ["images"]
#         output_layer_names  = ["output"]
        
#         # Export the model
#         print(f'Starting export with onnx {onnx.__version__}.')
#         torch.onnx.export(self.net,
#                         im,
#                         f               = model_path,
#                         verbose         = False,
#                         opset_version   = 12,
#                         training        = torch.onnx.TrainingMode.EVAL,
#                         do_constant_folding = True,
#                         input_names     = input_layer_names,
#                         output_names    = output_layer_names,
#                         dynamic_axes    = None)

#         # Checks
#         model_onnx = onnx.load(model_path)  # load onnx model
#         onnx.checker.check_model(model_onnx)  # check onnx model

#         # Simplify onnx
#         if simplify:
#             import onnxsim
#             print(f'Simplifying with onnx-simplifier {onnxsim.__version__}.')
#             model_onnx, check = onnxsim.simplify(
#                 model_onnx,
#                 dynamic_input_shape=False,
#                 input_shapes=None)
#             assert check, 'assert check failed'
#             onnx.save(model_onnx, model_path)

#         print('Onnx model save as {}'.format(model_path))

#     def get_map_txt(self, image_id, image, class_names, map_out_path):
#         f = open(os.path.join(map_out_path, "detection-results/"+image_id+".txt"),"w") 
#         image_shape = np.array(np.shape(image)[0:2])
#         #---------------------------------------------------------#
#         #   在这里将图像转换成RGB图像，防止灰度图在预测时报错。
#         #   代码仅仅支持RGB图像的预测，所有其它类型的图像都会转化成RGB
#         #---------------------------------------------------------#
#         image       = cvtColor(image)
#         #---------------------------------------------------------#
#         #   给图像增加灰条，实现不失真的resize
#         #   也可以直接resize进行识别
#         #---------------------------------------------------------#
#         image_data  = resize_image(image, (self.input_shape[1],self.input_shape[0]), self.letterbox_image)
#         #---------------------------------------------------------#
#         #   添加上batch_size维度
#         #---------------------------------------------------------#
#         image_data  = np.expand_dims(np.transpose(preprocess_input(np.array(image_data, dtype='float32')), (2, 0, 1)), 0)

#         with torch.no_grad():
#             images = torch.from_numpy(image_data)
#             if self.cuda:
#                 images = images.cuda()
#             #---------------------------------------------------------#
#             #   将图像输入网络当中进行预测！
#             #---------------------------------------------------------#
#             outputs = self.net(images)
#             # outputs = self.bbox_util.decode_box(outputs)
#             #---------------------------------------------------------#
#             #   将预测框进行堆叠，然后进行非极大抑制
#             #---------------------------------------------------------#
#             results = non_max_suppression(torch.cat(outputs, 1), self.num_classes, self.input_shape, 
#                         image_shape, self.letterbox_image, conf_thres = self.confidence, nms_thres = self.nms_iou)
                                                    
#             if results[0] is None: 
#                 return 

#             top_label   = np.array(results[0][:, 6], dtype = 'int32')
#             top_conf    = results[0][:, 4] * results[0][:, 5]
#             top_boxes   = results[0][:, :4]

#         for i, c in list(enumerate(top_label)):
#             predicted_class = self.class_names[int(c)]
#             box             = top_boxes[i]
#             score           = str(top_conf[i])

#             top, left, bottom, right = box
#             if predicted_class not in class_names:
#                 continue

#             f.write("%s %s %s %s %s %s\n" % (predicted_class, score[:6], str(int(left)), str(int(top)), str(int(right)),str(int(bottom))))

#         f.close()
#         return 

# # import colorsys
# # import os
# # import time

# # import numpy as np
# # import torch
# # import torch.nn as nn
# # import cv2
# # from PIL import ImageDraw, ImageFont, Image

# # from nets.yolo4_effnetv2s_nose_dhead import YoloBody
# # from utils.utils import (cvtColor, get_anchors, get_classes, preprocess_input,
# #                          resize_image, show_config)
# # from utils.utils_bbox import DecodeBox, DecodeBoxNP

# # '''
# # 训练自己的数据集必看注释！
# # '''
# # class YOLO(object):
# #     _defaults = {
# #         #--------------------------------------------------------------------------#
# #         #   使用自己训练好的模型进行预测一定要修改model_path和classes_path！
# #         #   model_path指向logs文件夹下的权值文件，classes_path指向model_data下的txt
# #         #
# #         #   训练好后logs文件夹下存在多个权值文件，选择验证集损失较低的即可。
# #         #   验证集损失较低不代表mAP较高，仅代表该权值在验证集上泛化性能较好。
# #         #   如果出现shape不匹配，同时要注意训练时的model_path和classes_path参数的修改
# #         #--------------------------------------------------------------------------#
# #         "model_path"        : 'logs/new/effnetv2s_nose_dhead_modify/Epoch200-Total_Loss0.0030.pth',
# #         "classes_path"      : 'model_data/pests_classes.txt',
# #         #---------------------------------------------------------------------#
# #         #   anchors_path代表先验框对应的txt文件，一般不修改。
# #         #   anchors_mask用于帮助代码找到对应的先验框，一般不修改。
# #         #---------------------------------------------------------------------#
# #         "anchors_path"      : 'model_data/yolo_anchors.txt',
# #         "anchors_mask"      : [[6, 7, 8], [3, 4, 5], [0, 1, 2]],
# #         #---------------------------------------------------------------------#
# #         #   输入图片的大小，必须为32的倍数。
# #         #---------------------------------------------------------------------#
# #         "input_shape"       : [640, 640],
# #         #---------------------------------------------------------------------#
# #         #   只有得分大于置信度的预测框会被保留下来
# #         #---------------------------------------------------------------------#
# #         "confidence"        : 0.01,
# #         #---------------------------------------------------------------------#
# #         #   非极大抑制所用到的nms_iou大小
# #         #---------------------------------------------------------------------#
# #         "nms_iou"           : 0.3,
# #         #---------------------------------------------------------------------#
# #         #   该变量用于控制是否使用letterbox_image对输入图像进行不失真的resize，
# #         #   在多次测试后，发现关闭letterbox_image直接resize的效果更好
# #         #---------------------------------------------------------------------#
# #         "letterbox_image"   : False,
# #         #-------------------------------#
# #         #   是否使用Cuda
# #         #   没有GPU可以设置成False
# #         #-------------------------------#
# #         "cuda"              : True,
# #     }

# #     @classmethod
# #     def get_defaults(cls, n):
# #         if n in cls._defaults:
# #             return cls._defaults[n]
# #         else:
# #             return "Unrecognized attribute name '" + n + "'"

# #     #---------------------------------------------------#
# #     #   初始化YOLO
# #     #---------------------------------------------------#
# #     def __init__(self, **kwargs):
# #         self.__dict__.update(self._defaults)
# #         for name, value in kwargs.items():
# #             setattr(self, name, value)
# #             self._defaults[name] = value 
            
# #         #---------------------------------------------------#
# #         #   获得种类和先验框的数量
# #         #---------------------------------------------------#
# #         self.class_names, self.num_classes  = get_classes(self.classes_path)
# #         self.anchors, self.num_anchors      = get_anchors(self.anchors_path)
# #         self.bbox_util                      = DecodeBox(self.anchors, self.num_classes, (self.input_shape[0], self.input_shape[1]), self.anchors_mask)

# #         #---------------------------------------------------#
# #         #   画框设置不同的颜色
# #         #---------------------------------------------------#
# #         hsv_tuples = [(x / self.num_classes, 1., 1.) for x in range(self.num_classes)]
# #         self.colors = list(map(lambda x: colorsys.hsv_to_rgb(*x), hsv_tuples))
# #         self.colors = list(map(lambda x: (int(x[0] * 255), int(x[1] * 255), int(x[2] * 255)), self.colors))
# #         self.generate()
        
# #         show_config(**self._defaults)

# #     #---------------------------------------------------#
# #     #   生成模型
# #     #---------------------------------------------------#
# #     def generate(self, onnx=False):
# #         #---------------------------------------------------#
# #         #   建立yolo模型，载入yolo模型的权重
# #         #---------------------------------------------------#
# #         print("[DEBUG] anchors_mask:", self.anchors_mask)
# #         print("[DEBUG] num_anchors per layer:", len(self.anchors_mask[0]))
# #         print("[DEBUG] num_classes:", self.num_classes)
# #         print("[DEBUG] model_path:", self.model_path)
# #         print("[DEBUG] input_shape:", self.input_shape)
# #         print("[DEBUG] classes_path:", self.classes_path)
# #         print("[DEBUG] anchors_path:", self.anchors_path)
# #         print("[DEBUG] letterbox_image:", self.letterbox_image)
# #         print("[DEBUG] backbone:", getattr(self, 'backbone', None))
# #         self.net    = YoloBody(len(self.anchors_mask[0]), self.num_classes)
# #         print("[DEBUG] YoloBody created with num_anchors:", len(self.anchors_mask[0]), "num_classes:", self.num_classes)
# #         device      = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
# #         self.net.load_state_dict(torch.load(self.model_path, map_location=device))
# #         self.net    = self.net.eval()
# #         print('{} model, anchors, and classes loaded.'.format(self.model_path))
# #         if not onnx:
# #             if self.cuda:
# #                 self.net = nn.DataParallel(self.net)
# #                 self.net = self.net.cuda()

# #     #---------------------------------------------------#
# #     #   检测图片
# #     #---------------------------------------------------#
# #     def detect_image(self, image, crop = False, count = False):
# #         #---------------------------------------------------#
# #         #   计算输入图片的高和宽
# #         #---------------------------------------------------#
# #         image_shape = np.array(np.shape(image)[0:2])
# #         #---------------------------------------------------------#
# #         #   在这里将图像转换成RGB图像，防止灰度图在预测时报错。
# #         #   代码仅仅支持RGB图像的预测，所有其它类型的图像都会转化成RGB
# #         #---------------------------------------------------------#
# #         image       = cvtColor(image)
# #         #---------------------------------------------------------#
# #         #   给图像增加灰条，实现不失真的resize
# #         #   也可以直接resize进行识别
# #         #---------------------------------------------------------#
# #         image_data  = resize_image(image, (self.input_shape[1],self.input_shape[0]), self.letterbox_image)
# #         #---------------------------------------------------------#
# #         #   添加上batch_size维度
# #         #---------------------------------------------------------#
# #         image_data  = np.expand_dims(np.transpose(preprocess_input(np.array(image_data, dtype='float32')), (2, 0, 1)), 0)

# #         with torch.no_grad():
# #             images = torch.from_numpy(image_data)
# #             if self.cuda:
# #                 images = images.cuda()
# #             #---------------------------------------------------------#
# #             #   将图像输入网络当中进行预测！
# #             #---------------------------------------------------------#
# #             outputs = self.net(images)
# #             outputs = self.bbox_util.decode_box(outputs)
# #             #---------------------------------------------------------#
# #             #   将预测框进行堆叠，然后进行非极大抑制
# #             #---------------------------------------------------------#
# #             results = self.bbox_util.non_max_suppression(torch.cat(outputs, 1), self.num_classes, self.input_shape, 
# #                         image_shape, self.letterbox_image, conf_thres = self.confidence, nms_thres = self.nms_iou)
                                                    
# #             if results[0] is None: 
# #                 return image

# #             top_label   = np.array(results[0][:, 6], dtype = 'int32')
# #             top_conf    = results[0][:, 4] * results[0][:, 5]
# #             top_boxes   = results[0][:, :4]
# #         #---------------------------------------------------------#
# #         #   设置字体与边框厚度
# #         #---------------------------------------------------------#
# #         font        = ImageFont.truetype(font='model_data/simhei.ttf', size=np.floor(3e-2 * image.size[1] + 0.5).astype('int32'))
# #         thickness   = int(max((image.size[0] + image.size[1]) // np.mean(self.input_shape), 1))
# #         #---------------------------------------------------------#
# #         #   计数
# #         #---------------------------------------------------------#
# #         if count:
# #             print("top_label:", top_label)
# #             classes_nums    = np.zeros([self.num_classes])
# #             for i in range(self.num_classes):
# #                 num = np.sum(top_label == i)
# #                 if num > 0:
# #                     print(self.class_names[i], " : ", num)
# #                 classes_nums[i] = num
# #             print("classes_nums:", classes_nums)
# #         #---------------------------------------------------------#
# #         #   是否进行目标的裁剪
# #         #---------------------------------------------------------#
# #         if crop:
# #             for i, c in list(enumerate(top_label)):
# #                 top, left, bottom, right = top_boxes[i]
# #                 top     = max(0, np.floor(top).astype('int32'))
# #                 left    = max(0, np.floor(left).astype('int32'))
# #                 bottom  = min(image.size[1], np.floor(bottom).astype('int32'))
# #                 right   = min(image.size[0], np.floor(right).astype('int32'))
                
# #                 dir_save_path = "img_crop"
# #                 if not os.path.exists(dir_save_path):
# #                     os.makedirs(dir_save_path)
# #                 crop_image = image.crop([left, top, right, bottom])
# #                 crop_image.save(os.path.join(dir_save_path, "crop_" + str(i) + ".png"), quality=95, subsampling=0)
# #                 print("save crop_" + str(i) + ".png to " + dir_save_path)
# #         #---------------------------------------------------------#
# #         #   图像绘制
# #         #---------------------------------------------------------#
# #         for i, c in list(enumerate(top_label)):
# #             predicted_class = self.class_names[int(c)]
# #             box             = top_boxes[i]
# #             score           = top_conf[i]

# #             top, left, bottom, right = box

# #             top     = max(0, np.floor(top).astype('int32'))
# #             left    = max(0, np.floor(left).astype('int32'))
# #             bottom  = min(image.size[1], np.floor(bottom).astype('int32'))
# #             right   = min(image.size[0], np.floor(right).astype('int32'))

# #             label = '{} {:.2f}'.format(predicted_class, score)
# #             draw = ImageDraw.Draw(image)
# #             label_size = draw.textsize(label, font)
# #             label = label.encode('utf-8')
# #             print(label, top, left, bottom, right)
            
# #             if top - label_size[1] >= 0:
# #                 text_origin = np.array([left, top - label_size[1]])
# #             else:
# #                 text_origin = np.array([left, top + 1])

# #             for i in range(thickness):
# #                 draw.rectangle([left + i, top + i, right - i, bottom - i], outline=self.colors[c])
# #             draw.rectangle([tuple(text_origin), tuple(text_origin + label_size)], fill=self.colors[c])
# #             draw.text(text_origin, str(label,'UTF-8'), fill=(0, 0, 0), font=font)
# #             del draw

# #         return image

# #     def get_FPS(self, image, test_interval):
# #         image_shape = np.array(np.shape(image)[0:2])
# #         #---------------------------------------------------------#
# #         #   在这里将图像转换成RGB图像，防止灰度图在预测时报错。
# #         #   代码仅仅支持RGB图像的预测，所有其它类型的图像都会转化成RGB
# #         #---------------------------------------------------------#
# #         image       = cvtColor(image)
# #         #---------------------------------------------------------#
# #         #   给图像增加灰条，实现不失真的resize
# #         #   也可以直接resize进行识别
# #         #---------------------------------------------------------#
# #         image_data  = resize_image(image, (self.input_shape[1],self.input_shape[0]), self.letterbox_image)
# #         #---------------------------------------------------------#
# #         #   添加上batch_size维度
# #         #---------------------------------------------------------#
# #         image_data  = np.expand_dims(np.transpose(preprocess_input(np.array(image_data, dtype='float32')), (2, 0, 1)), 0)

# #         with torch.no_grad():
# #             images = torch.from_numpy(image_data)
# #             if self.cuda:
# #                 images = images.cuda()
# #             #---------------------------------------------------------#
# #             #   将图像输入网络当中进行预测！
# #             #---------------------------------------------------------#
# #             outputs = self.net(images)
# #             outputs = self.bbox_util.decode_box(outputs)
# #             #---------------------------------------------------------#
# #             #   将预测框进行堆叠，然后进行非极大抑制
# #             #---------------------------------------------------------#
# #             results = self.bbox_util.non_max_suppression(torch.cat(outputs, 1), self.num_classes, self.input_shape, 
# #                         image_shape, self.letterbox_image, conf_thres=self.confidence, nms_thres=self.nms_iou)
                                                    
# #         t1 = time.time()
# #         for _ in range(test_interval):
# #             with torch.no_grad():
# #                 #---------------------------------------------------------#
# #                 #   将图像输入网络当中进行预测！
# #                 #---------------------------------------------------------#
# #                 outputs = self.net(images)
# #                 outputs = self.bbox_util.decode_box(outputs)
# #                 #---------------------------------------------------------#
# #                 #   将预测框进行堆叠，然后进行非极大抑制
# #                 #---------------------------------------------------------#
# #                 results = self.bbox_util.non_max_suppression(torch.cat(outputs, 1), self.num_classes, self.input_shape, 
# #                             image_shape, self.letterbox_image, conf_thres=self.confidence, nms_thres=self.nms_iou)
                            
# #         t2 = time.time()
# #         tact_time = (t2 - t1) / test_interval
# #         return tact_time

# #     def detect_heatmap(self, image, heatmap_save_path):
# #         import cv2
# #         import matplotlib.pyplot as plt
# #         def sigmoid(x):
# #             y = 1.0 / (1.0 + np.exp(-x))
# #             return y
# #         #---------------------------------------------------------#
# #         #   在这里将图像转换成RGB图像，防止灰度图在预测时报错。
# #         #   代码仅仅支持RGB图像的预测，所有其它类型的图像都会转化成RGB
# #         #---------------------------------------------------------#
# #         image       = cvtColor(image)
# #         #---------------------------------------------------------#
# #         #   给图像增加灰条，实现不失真的resize
# #         #   也可以直接resize进行识别
# #         #---------------------------------------------------------#
# #         image_data  = resize_image(image, (self.input_shape[1],self.input_shape[0]), self.letterbox_image)
# #         #---------------------------------------------------------#
# #         #   添加上batch_size维度
# #         #---------------------------------------------------------#
# #         image_data  = np.expand_dims(np.transpose(preprocess_input(np.array(image_data, dtype='float32')), (2, 0, 1)), 0)

# #         with torch.no_grad():
# #             images = torch.from_numpy(image_data)
# #             if self.cuda:
# #                 images = images.cuda()
# #             #---------------------------------------------------------#
# #             #   将图像输入网络当中进行预测！
# #             #---------------------------------------------------------#
# #             outputs = self.net(images)
        
# #         plt.imshow(image, alpha=1)
# #         plt.axis('off')
# #         mask    = np.zeros((image.size[1], image.size[0]))
# #         for sub_output in outputs:
# #             sub_output = sub_output.cpu().numpy()
# #             b, c, h, w = np.shape(sub_output)
# #             sub_output = np.transpose(np.reshape(sub_output, [b, 3, -1, h, w]), [0, 3, 4, 1, 2])[0]
# #             score      = np.max(sigmoid(sub_output[..., 4]), -1)
# #             score      = cv2.resize(score, (image.size[0], image.size[1]))
# #             normed_score    = (score * 255).astype('uint8')
# #             mask            = np.maximum(mask, normed_score)
            
# #         plt.imshow(mask, alpha=0.5, interpolation='nearest', cmap="jet")

# #         plt.axis('off')
# #         plt.subplots_adjust(top=1, bottom=0, right=1,  left=0, hspace=0, wspace=0)
# #         plt.margins(0, 0)
# #         plt.savefig(heatmap_save_path, dpi=200, bbox_inches='tight', pad_inches = -0.1)
# #         print("Save to the " + heatmap_save_path)
# #         plt.show()

# #     def convert_to_onnx(self, simplify, model_path):
# #         import onnx
# #         self.generate(onnx=True)

# #         im                  = torch.zeros(1, 3, *self.input_shape).to('cpu')  # image size(1, 3, 512, 512) BCHW
# #         input_layer_names   = ["images"]
# #         output_layer_names  = ["output"]
        
# #         # Export the model
# #         print(f'Starting export with onnx {onnx.__version__}.')
# #         torch.onnx.export(self.net,
# #                         im,
# #                         f               = model_path,
# #                         verbose         = False,
# #                         opset_version   = 12,
# #                         training        = torch.onnx.TrainingMode.EVAL,
# #                         do_constant_folding = True,
# #                         input_names     = input_layer_names,
# #                         output_names    = output_layer_names,
# #                         dynamic_axes    = None)

# #         # Checks
# #         model_onnx = onnx.load(model_path)  # load onnx model
# #         onnx.checker.check_model(model_onnx)  # check onnx model

# #         # Simplify onnx
# #         if simplify:
# #             import onnxsim
# #             print(f'Simplifying with onnx-simplifier {onnxsim.__version__}.')
# #             model_onnx, check = onnxsim.simplify(
# #                 model_onnx,
# #                 dynamic_input_shape=False,
# #                 input_shapes=None)
# #             assert check, 'assert check failed'
# #             onnx.save(model_onnx, model_path)

# #         print('Onnx model save as {}'.format(model_path))

# #     def get_map_txt(self, image_id, image, class_names, map_out_path):
# #     # 检查输出路径（添加打印）
# #         txt_path = os.path.join(map_out_path, "detection-results/", image_id + ".txt")
# #         print(f"正在处理: {image_id} 输出路径: {txt_path}")

# #         # 检查输入图像的有效性（添加打印）
# #         if image is None or image.size == 0:
# #             print(f"错误：输入图像 {image_id} 为空或无效")
# #             return
        
# #         # 原始图像尺寸打印
# #         image_shape = np.array(np.shape(image)[0:2])
# #         print(f"原始图像尺寸: {image_shape[0]}x{image_shape[1]}")
        
# #         try:
# #             # 创建输出文件（原代码保留）
# #             f = open(txt_path, "w") 
            
# #             # ---------------------------------------------------------#
# #             #   在这里将图像转换成RGB图像，防止灰度图在预测时报错。
# #             #   代码仅仅支持RGB图像的预测，所有其它类型的图像都会转化成RGB
# #             # ---------------------------------------------------------#
# #             image = cvtColor(image)
# #             print(f"图像转换后格式: {image.mode if hasattr(image, 'mode') else type(image)}")

# #             # ---------------------------------------------------------#
# #             #   给图像增加灰条，实现不失真的resize
# #             #   也可以直接resize进行识别
# #             # ---------------------------------------------------------#
# #             input_shape = (self.input_shape[1], self.input_shape[0])
# #             image_data = resize_image(image, input_shape, self.letterbox_image)
# #             print(f"缩放后尺寸: {image_data.size if hasattr(image_data, 'size') else image_data.shape}")

# #             # ---------------------------------------------------------#
# #             #   添加上batch_size维度
# #             # ---------------------------------------------------------#
# #             image_data = np.expand_dims(np.transpose(preprocess_input(np.array(image_data, dtype='float32')), (2, 0, 1)), 0)
# #             print(f"预处理后数据形状: {image_data.shape}")

# #             with torch.no_grad():
# #                 images = torch.from_numpy(image_data)
# #                 if self.cuda:
# #                     images = images.cuda()
                    
# #                 # ---------------------------------------------------------#
# #                 #   将图像输入网络当中进行预测！
# #                 # ---------------------------------------------------------#
# #                 outputs = self.net(images)
# #                 # 打印原始输出结构（添加）
# #                 print(f"模型输出结构: {[o.shape for o in outputs] if isinstance(outputs, (list, tuple)) else outputs.shape}")

# #                 outputs = self.bbox_util.decode_box(outputs)
# #                 print(f"解码后输出形状: {outputs[0].shape if outputs else '空输出'}")

# #                 # ---------------------------------------------------------#
# #                 #   将预测框进行堆叠，然后进行非极大抑制
# #                 # ---------------------------------------------------------#
# #                 results = self.bbox_util.non_max_suppression(
# #                     torch.cat(outputs, 1), 
# #                     self.num_classes, 
# #                     self.input_shape,
# #                     image_shape, 
# #                     self.letterbox_image, 
# #                     conf_thres=self.confidence, 
# #                     nms_thres=self.nms_iou
# #                 )
# #                 # 关键点：检查NMS结果（添加详细打印）                                                
# #                 if results[0] is None: 
# #                     print(f"警告: 未检测到任何目标 (置信度阈值={self.confidence}, NMS阈值={self.nms_iou})")
# #                     return 
# #                 else:
# #                     print(f"检测到 {len(results[0])} 个候选目标")

# #                 top_label = np.array(results[0][:, 6], dtype='int32')
# #                 top_conf = results[0][:, 4] * results[0][:, 5]
# #                 top_boxes = results[0][:, :4]

# #             # 类别匹配计数器（添加）
# #             valid_count = 0
# #             skip_count = 0
            
# #             for i, c in list(enumerate(top_label)):
# #                 predicted_class = self.class_names[int(c)]
# #                 box = top_boxes[i]
# #                 score = str(top_conf[i])

# #                 top, left, bottom, right = box
# #                 # 打印原始检测结果（添加）
# #                 print(f"原始检测: {predicted_class}({int(c)}) 置信度:{float(score):.3f} 位置:{box}")

# #                 if predicted_class not in class_names:
# #                     print(f"跳过类别: {predicted_class} (不在评估类别列表中)")
# #                     skip_count += 1
# #                     continue

# #                 # 写入前检查坐标值（添加）
# #                 if any(np.isnan(box)) or any(np.isinf(box)):
# #                     print(f"错误: 检测框 {box} 包含非法值!")
# #                     continue
                    
# #                 f.write("%s %s %s %s %s %s\n" % (predicted_class, score[:6], str(int(left)), str(int(top)), str(int(right)), str(int(bottom))))
# #                 valid_count += 1

# #             print(f"结果统计: 有效检测={valid_count}, 跳过类别={skip_count}")
# #             if valid_count == 0:
# #                 print(f"警告: 虽然检测到 {len(results[0])} 个目标，但最终写入0条数据")

# #         except Exception as e:
# #             print(f"处理 {image_id} 时发生严重错误: {str(e)}")
# #             import traceback
# #             traceback.print_exc()
# #         finally:
# #             f.close()
# #         return
# #     # def get_map_txt(self, image_id, image, class_names, map_out_path):
# #     #     f = open(os.path.join(map_out_path, "detection-results/"+image_id+".txt"),"w") 
# #     #     image_shape = np.array(np.shape(image)[0:2])
# #     #     #---------------------------------------------------------#
# #     #     #   在这里将图像转换成RGB图像，防止灰度图在预测时报错。
# #     #     #   代码仅仅支持RGB图像的预测，所有其它类型的图像都会转化成RGB
# #     #     #---------------------------------------------------------#
# #     #     image       = cvtColor(image)
# #     #     #---------------------------------------------------------#
# #     #     #   给图像增加灰条，实现不失真的resize
# #     #     #   也可以直接resize进行识别
# #     #     #---------------------------------------------------------#
# #     #     image_data  = resize_image(image, (self.input_shape[1],self.input_shape[0]), self.letterbox_image)
# #     #     #---------------------------------------------------------#
# #     #     #   添加上batch_size维度
# #     #     #---------------------------------------------------------#
# #     #     image_data  = np.expand_dims(np.transpose(preprocess_input(np.array(image_data, dtype='float32')), (2, 0, 1)), 0)

# #     #     with torch.no_grad():
# #     #         images = torch.from_numpy(image_data)
# #     #         if self.cuda:
# #     #             images = images.cuda()
# #     #         #---------------------------------------------------------#
# #     #         #   将图像输入网络当中进行预测！
# #     #         #---------------------------------------------------------#
# #     #         outputs = self.net(images)
# #     #         outputs = self.bbox_util.decode_box(outputs)
# #     #         #---------------------------------------------------------#
# #     #         #   将预测框进行堆叠，然后进行非极大抑制
# #     #         #---------------------------------------------------------#
# #     #         results = self.bbox_util.non_max_suppression(torch.cat(outputs, 1), self.num_classes, self.input_shape, 
# #     #                     image_shape, self.letterbox_image, conf_thres = self.confidence, nms_thres = self.nms_iou)
                                                    
# #     #         if results[0] is None: 
# #     #             return 

# #     #         top_label   = np.array(results[0][:, 6], dtype = 'int32')
# #     #         top_conf    = results[0][:, 4] * results[0][:, 5]
# #     #         top_boxes   = results[0][:, :4]

# #     #     for i, c in list(enumerate(top_label)):
# #     #         predicted_class = self.class_names[int(c)]
# #     #         box             = top_boxes[i]
# #     #         score           = str(top_conf[i])

# #     #         top, left, bottom, right = box
# #     #         if predicted_class not in class_names:
# #     #             continue

# #     #         f.write("%s %s %s %s %s %s\n" % (predicted_class, score[:6], str(int(left)), str(int(top)), str(int(right)),str(int(bottom))))

# #     #     f.close()
# #     #     return 

# # # class YOLO_ONNX(object):
# # #     _defaults = {
# # #         #--------------------------------------------------------------------------#
# # #         #   使用自己训练好的模型进行预测一定要修改onnx_path和classes_path！
# # #         #   onnx_path指向logs文件夹下的权值文件，classes_path指向model_data下的txt
# # #         #
# # #         #   训练好后logs文件夹下存在多个权值文件，选择验证集损失较低的即可。
# # #         #   验证集损失较低不代表mAP较高，仅代表该权值在验证集上泛化性能较好。
# # #         #   如果出现shape不匹配，同时要注意训练时的onnx_path和classes_path参数的修改
# # #         #--------------------------------------------------------------------------#
# # #         "onnx_path"         : 'model_data/models.onnx',
# # #         "classes_path"      : 'model_data/pests_classes.txt',
# # #         #---------------------------------------------------------------------#
# # #         #   anchors_path代表先验框对应的txt文件，一般不修改。
# # #         #   anchors_mask用于帮助代码找到对应的先验框，一般不修改。
# # #         #---------------------------------------------------------------------#
# # #         "anchors_path"      : 'model_data/yolo_anchors.txt',
# # #         "anchors_mask"      : [[6, 7, 8], [3, 4, 5], [0, 1, 2]],
# # #         #---------------------------------------------------------------------#
# # #         #   输入图片的大小，必须为32的倍数。
# # #         #---------------------------------------------------------------------#
# # #         "input_shape"       : [640, 640],
# # #         #---------------------------------------------------------------------#
# # #         #   只有得分大于置信度的预测框会被保留下来
# # #         #---------------------------------------------------------------------#
# # #         "confidence"        : 0.5,
# # #         #---------------------------------------------------------------------#
# # #         #   非极大抑制所用到的nms_iou大小
# # #         #---------------------------------------------------------------------#
# # #         "nms_iou"           : 0.3,
# # #         #---------------------------------------------------------------------#
# # #         #   该变量用于控制是否使用letterbox_image对输入图像进行不失真的resize，
# # #         #   在多次测试后，发现关闭letterbox_image直接resize的效果更好
# # #         #---------------------------------------------------------------------#
# # #         "letterbox_image"   : True
# # #     }
    
# # #     @classmethod
# # #     def get_defaults(cls, n):
# # #         if n in cls._defaults:
# # #             return cls._defaults[n]
# # #         else:
# # #             return "Unrecognized attribute name '" + n + "'"

# # #     #---------------------------------------------------#
# # #     #   初始化YOLO
# # #     #---------------------------------------------------#
# # #     def __init__(self, **kwargs):
# # #         self.__dict__.update(self._defaults)
# # #         for name, value in kwargs.items():
# # #             setattr(self, name, value)
# # #             self._defaults[name] = value 
            
# # #         import onnxruntime
# # #         self.onnx_session   = onnxruntime.InferenceSession(self.onnx_path)
# # #         # 获得所有的输入node
# # #         self.input_name     = self.get_input_name()
# # #         # 获得所有的输出node
# # #         self.output_name    = self.get_output_name()

# # #         #---------------------------------------------------#
# # #         #   获得种类和先验框的数量
# # #         #---------------------------------------------------#
# # #         self.class_names, self.num_classes  = self.get_classes(self.classes_path)
# # #         self.anchors, self.num_anchors      = self.get_anchors(self.anchors_path)
# # #         self.bbox_util                      = DecodeBoxNP(self.anchors, self.num_classes, (self.input_shape[0], self.input_shape[1]), self.anchors_mask)

# # #         #---------------------------------------------------#
# # #         #   画框设置不同的颜色
# # #         #---------------------------------------------------#
# # #         hsv_tuples  = [(x / self.num_classes, 1., 1.) for x in range(self.num_classes)]
# # #         self.colors = list(map(lambda x: colorsys.hsv_to_rgb(*x), hsv_tuples))
# # #         self.colors = list(map(lambda x: (int(x[0] * 255), int(x[1] * 255), int(x[2] * 255)), self.colors))

# # #         show_config(**self._defaults)
 
# # #     def get_classes(self, classes_path):
# # #         with open(classes_path, encoding='utf-8') as f:
# # #             class_names = f.readlines()
# # #         class_names = [c.strip() for c in class_names]
# # #         return class_names, len(class_names)
    
# # #     def get_anchors(self, anchors_path):
# # #         '''loads the anchors from a file'''
# # #         with open(anchors_path, encoding='utf-8') as f:
# # #             anchors = f.readline()
# # #         anchors = [float(x) for x in anchors.split(',')]
# # #         anchors = np.array(anchors).reshape(-1, 2)
# # #         return anchors, len(anchors)

# # #     def get_input_name(self):
# # #         # 获得所有的输入node
# # #         input_name=[]
# # #         for node in self.onnx_session.get_inputs():
# # #             input_name.append(node.name)
# # #         return input_name
 
# # #     def get_output_name(self):
# # #         # 获得所有的输出node
# # #         output_name=[]
# # #         for node in self.onnx_session.get_outputs():
# # #             output_name.append(node.name)
# # #         return output_name
 
# # #     def get_input_feed(self,image_tensor):
# # #         # 利用input_name获得输入的tensor
# # #         input_feed={}
# # #         for name in self.input_name:
# # #             input_feed[name]=image_tensor
# # #         return input_feed
    
# # #     #---------------------------------------------------#
# # #     #   对输入图像进行resize
# # #     #---------------------------------------------------#
# # #     def resize_image(self, image, size, letterbox_image, mode='PIL'):
# # #         if mode == 'PIL':
# # #             iw, ih  = image.size
# # #             w, h    = size

# # #             if letterbox_image:
# # #                 scale   = min(w/iw, h/ih)
# # #                 nw      = int(iw*scale)
# # #                 nh      = int(ih*scale)

# # #                 image   = image.resize((nw,nh), Image.BICUBIC)
# # #                 new_image = Image.new('RGB', size, (128,128,128))
# # #                 new_image.paste(image, ((w-nw)//2, (h-nh)//2))
# # #             else:
# # #                 new_image = image.resize((w, h), Image.BICUBIC)
# # #         else:
# # #             image = np.array(image)
# # #             if letterbox_image:
# # #                 # 获得现在的shape
# # #                 shape       = np.shape(image)[:2]
# # #                 # 获得输出的shape
# # #                 if isinstance(size, int):
# # #                     size    = (size, size)

# # #                 # 计算缩放的比例
# # #                 r = min(size[0] / shape[0], size[1] / shape[1])

# # #                 # 计算缩放后图片的高宽
# # #                 new_unpad   = int(round(shape[1] * r)), int(round(shape[0] * r))
# # #                 dw, dh      = size[1] - new_unpad[0], size[0] - new_unpad[1]

# # #                 # 除以2以padding到两边
# # #                 dw          /= 2  
# # #                 dh          /= 2
        
# # #                 # 对图像进行resize
# # #                 if shape[::-1] != new_unpad:  # resize
# # #                     image = cv2.resize(image, new_unpad, interpolation=cv2.INTER_LINEAR)
# # #                 top, bottom = int(round(dh - 0.1)), int(round(dh + 0.1))
# # #                 left, right = int(round(dw - 0.1)), int(round(dw + 0.1))
        
# # #                 new_image = cv2.copyMakeBorder(image, top, bottom, left, right, cv2.BORDER_CONSTANT, value=(128, 128, 128))  # add border
# # #             else:
# # #                 new_image = cv2.resize(image, (w, h))

# # #         return new_image
 
# # #     def detect_image(self, image):
# # #         image_shape = np.array(np.shape(image)[0:2])
# # #         #---------------------------------------------------------#
# # #         #   在这里将图像转换成RGB图像，防止灰度图在预测时报错。
# # #         #   代码仅仅支持RGB图像的预测，所有其它类型的图像都会转化成RGB
# # #         #---------------------------------------------------------#
# # #         image       = cvtColor(image)
 
# # #         image_data  = self.resize_image(image, self.input_shape, True)
# # #         #---------------------------------------------------------#
# # #         #   添加上batch_size维度
# # #         #   h, w, 3 => 3, h, w => 1, 3, h, w
# # #         #---------------------------------------------------------#
# # #         image_data  = np.expand_dims(np.transpose(preprocess_input(np.array(image_data, dtype='float32')), (2, 0, 1)), 0)
 
# # #         input_feed  = self.get_input_feed(image_data)
# # #         outputs     = self.onnx_session.run(output_names=self.output_name, input_feed=input_feed)

# # #         feature_map_shape   = [[int(j / (2 ** (i + 3))) for j in self.input_shape] for i in range(len(self.anchors_mask))][::-1]
# # #         for i in range(len(self.anchors_mask)):
# # #             outputs[i] = np.reshape(outputs[i], (1, len(self.anchors_mask[i]) * (5 + self.num_classes), feature_map_shape[i][0], feature_map_shape[i][1]))
        
# # #         outputs = self.bbox_util.decode_box(outputs)
# # #         #---------------------------------------------------------#
# # #         #   将预测框进行堆叠，然后进行非极大抑制
# # #         #---------------------------------------------------------#
# # #         results = self.bbox_util.non_max_suppression(np.concatenate(outputs, 1), self.num_classes, self.input_shape, 
# # #                     image_shape, self.letterbox_image, conf_thres = self.confidence, nms_thres = self.nms_iou)
                                                
# # #         if results[0] is None: 
# # #             return image

# # #         top_label   = np.array(results[0][:, 6], dtype = 'int32')
# # #         top_conf    = results[0][:, 4] * results[0][:, 5]
# # #         top_boxes   = results[0][:, :4]

# # #         #---------------------------------------------------------#
# # #         #   设置字体与边框厚度
# # #         #---------------------------------------------------------#
# # #         font        = ImageFont.truetype(font='model_data/simhei.ttf', size=np.floor(3e-2 * image.size[1] + 0.5).astype('int32'))
# # #         thickness   = int(max((image.size[0] + image.size[1]) // np.mean(self.input_shape), 1))

# # #         #---------------------------------------------------------#
# # #         #   图像绘制
# # #         #---------------------------------------------------------#
# # #         for i, c in list(enumerate(top_label)):
# # #             predicted_class = self.class_names[int(c)]
# # #             box             = top_boxes[i]
# # #             score           = top_conf[i]

# # #             top, left, bottom, right = box

# # #             top     = max(0, np.floor(top).astype('int32'))
# # #             left    = max(0, np.floor(left).astype('int32'))
# # #             bottom  = min(image.size[1], np.floor(bottom).astype('int32'))
# # #             right   = min(image.size[0], np.floor(right).astype('int32'))

# # #             label = '{} {:.2f}'.format(predicted_class, score)
# # #             draw = ImageDraw.Draw(image)
# # #             label_size = draw.textsize(label, font)
# # #             label = label.encode('utf-8')
# # #             print(label, top, left, bottom, right)
            
# # #             if top - label_size[1] >= 0:
# # #                 text_origin = np.array([left, top - label_size[1]])
# # #             else:
# # #                 text_origin = np.array([left, top + 1])

# # #             for i in range(thickness):
# # #                 draw.rectangle([left + i, top + i, right - i, bottom - i], outline=self.colors[c])
# # #             draw.rectangle([tuple(text_origin), tuple(text_origin + label_size)], fill=self.colors[c])
# # #             draw.text(text_origin, str(label,'UTF-8'), fill=(0, 0, 0), font=font)
# # #             del draw

# # #         return image
# -------------------------------------#
#       创建YOLO类
# -------------------------------------#
import os
from importlib import import_module
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

from PIL import Image

try:
    from .utils.utils import DecodeBox, non_max_suppression
    from .utils import utils_bbox
except ImportError:
    from utils.utils import DecodeBox, non_max_suppression
    import utils.utils_bbox as utils_bbox


BASE_DIR = Path(__file__).resolve().parent


def _import_yolo_body(module_name):
    candidates = []
    if __package__:
        package_prefix = f"{__package__}.nets" if not __package__.endswith(".nets") else __package__
        candidates.append(f"{package_prefix}.{module_name}")
    candidates.append(f"nets.{module_name}")

    last_error = None
    for candidate in candidates:
        try:
            return import_module(candidate).YoloBody
        except ModuleNotFoundError as exc:
            last_error = exc

    if last_error is not None:
        raise last_error
    raise ModuleNotFoundError(f"Unable to import YoloBody from {module_name}")

def cvtColor(image):
    if len(np.shape(image)) == 3 and np.shape(image)[2] == 3:
        return image 
    else:
        image = image.convert('RGB')
        return image 
    
def resize_image(image, size, letterbox_image):
    iw, ih  = image.size
    w, h    = size
    if letterbox_image:
        scale   = min(w/iw, h/ih)
        nw      = int(iw*scale)
        nh      = int(ih*scale)

        image   = image.resize((nw,nh), Image.BICUBIC)
        new_image = Image.new('RGB', size, (128,128,128))
        new_image.paste(image, ((w-nw)//2, (h-nh)//2))
    else:
        new_image = image.resize((w, h), Image.BICUBIC)
    return new_image

def preprocess_input(image):
    image /= 255.0
    return image

# --------------------------------------------#
#   使用自己训练好的模型预测需要修改2个参数
#   model_path和classes_path都需要修改！
#   如果出现shape不匹配，一定要注意
#   训练时的model_path和classes_path参数的修改
# --------------------------------------------#
class YOLO(object):
    _defaults = {
        "model_path": str(BASE_DIR / "weights" / "Epoch200-Total_Loss8.7340.pth"),
        "anchors_path": str(BASE_DIR / "model_data" / "yolo_anchors.txt"),
        "anchors_mask": [[6, 7, 8], [3, 4, 5], [0, 1, 2]],
        "classes_path": str(BASE_DIR / "model_data" / "pests_classes.txt"),
        "input_shape" : [640, 640],
        "confidence": 0.5,
        "iou": 0.3,
        "letterbox_image"   : False,
        "cuda": torch.cuda.is_available(),
        "backbone": 'effnetv2s_nose_dhead',
    }

    @classmethod
    def get_defaults(cls, n):
        if n in cls._defaults:
            return cls._defaults[n]
        else:
            return "Unrecognized attribute name '" + n + "'"

    # ---------------------------------------------------#
    #   初始化YOLO
    # ---------------------------------------------------#
    def __init__(self, **kwargs):
        self.__dict__.update(self._defaults)
        if 'model_path' in kwargs:
            self.model_path = kwargs['model_path']
        if 'confidence' in kwargs:
            self.confidence = kwargs['confidence']
        if 'iou' in kwargs:
            self.iou = kwargs['iou']
        if 'backbone' in kwargs:
            self.backbone = kwargs['backbone']
        self.class_names, self.num_classes= self._get_class()
        self.anchors = self._get_anchors()
        self.anchorsB, self.num_anchors = self._get_anchorsB()
        self.bbox_util = utils_bbox.DecodeBox(
            self.anchorsB,
            self.num_classes,
            (self.input_shape[0], self.input_shape[1]),
            self.anchors_mask,
        )
        self.generate()

    # ---------------------------------------------------#
    #   获得所有的分类
    # ---------------------------------------------------#
    def _get_class(self):
        classes_path = os.path.expanduser(self.classes_path)
        with open(classes_path) as f:
            class_names = f.readlines()
        class_names = [c.strip() for c in class_names]
        return class_names, len(class_names)

    # ---------------------------------------------------#
    #   获得所有的先验框
    # ---------------------------------------------------#
    def _get_anchorsB(self):
        '''loads the anchors from a file'''
        anchors_path = os.path.expanduser(self.anchors_path)
        with open(anchors_path, encoding='utf-8') as f:
            anchors = f.readline()
        anchors = [float(x) for x in anchors.split(',')]
        anchors = np.array(anchors).reshape(-1, 2)
        return anchors, len(anchors)
    
    def _get_anchors(self):
        anchors_path = os.path.expanduser(self.anchors_path)
        with open(anchors_path) as f:
            anchors = f.readline()
        anchors = [float(x) for x in anchors.split(',')]
        return np.array(anchors).reshape([-1, 3, 2])[::-1, :, :]

    # ---------------------------------------------------#
    #   生成模型
    # ---------------------------------------------------#
    def generate(self):
        # ---------------------------------------------------#
        #   建立yolov4模型
        # ---------------------------------------------------#
        backbone_modules = {
            'darknet53': 'yolo4_darknet53',
            'effnetv2s': 'yolo4_effnetv2s',
            'effnetv2m': 'yolo4_effnetv2m',
            'effnetv2l': 'yolo4_effnetv2l',
            'effnetv2s_cbam': 'yolo4_effnetv2s_cbam',
            'effnetv2s_bam': 'yolo4_effnetv2s_bam',
            'effnetv2s_ca': 'yolo4_effnetv2s_ca',
            'effnetv2s_nose': 'yolo4_effnetv2s_nose',
            'effnetv2s_nose_dhead': 'yolo4_effnetv2s_nose_dhead',
        }
        module_name = backbone_modules.get(self.backbone)
        if module_name is None:
            raise ValueError(f"Unsupported backbone: {self.backbone}")

        YoloBody = _import_yolo_body(module_name)
        self.net = YoloBody(len(self.anchors[0]), len(self.class_names)).eval()

        # ---------------------------------------------------#
        #   载入yolov4模型的权重
        # ---------------------------------------------------#
        print('Loading weights into state dict...')
        device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        state_dict = torch.load(self.model_path, map_location=device)
        self.net.load_state_dict(state_dict)
        print('Finished!')

        if self.cuda:
            self.net = nn.DataParallel(self.net)
            self.net = self.net.cuda()

        print('{} model, anchors, and classes loaded.'.format(self.model_path))

    # ---------------------------------------------------#
    #   检测图片
    # ---------------------------------------------------#
    def detect_image(self, image):
        # ---------------------------------------------------------#
        #   在这里将图像转换成RGB图像，防止灰度图在预测时报错。
        # ---------------------------------------------------------#
        image = image.convert('RGB')

        iw, ih = image.size
        # ---------------------------------------------------------#
        #   尺寸调整舍入到最接近的16的倍数。
        # ---------------------------------------------------------#
        fw = 32 + 16 * 2 * round((iw - 32) / 16 / 2)
        fh = 32 + 16 * 2 * round((ih - 32) / 16 / 2)

        image = image.resize((fw, fh))

        yolo_decodes = []
        for i in range(3):
            yolo_decodes.append(DecodeBox(self.anchors[i], len(self.class_names), (fw, fh)))
        # ---------------------------------------------------------#
        #   将调整后的图像转换成NumPy数组，并将像素值缩放到0到1之间，然后重新排列数组的维度
        # ---------------------------------------------------------#
        photo = np.array(image, dtype=np.float32) / 255.0
        photo = np.transpose(photo, (2, 0, 1))
        # ---------------------------------------------------------#
        #   添加上batch_size维度
        # ---------------------------------------------------------#
        images = [photo]

        with torch.no_grad():
            images = torch.from_numpy(np.asarray(images))
            if self.cuda:
                images = images.cuda()

            # ---------------------------------------------------------#
            #   将图像输入网络当中进行预测！
            # ---------------------------------------------------------#
            outputs = self.net(images)
            output_list = []
            for i in range(3):
                output_list.append(yolo_decodes[i](outputs[i]))

            # ---------------------------------------------------------#
            #   将预测框进行堆叠，然后进行非极大抑制
            # ---------------------------------------------------------#
            output = torch.cat(output_list, 1)
            batch_detections = non_max_suppression(output, len(self.class_names),
                                                   conf_thres=self.confidence,
                                                   nms_thres=self.iou)

            # ---------------------------------------------------------#
            #   如果没有检测出物体，返回原图
            # ---------------------------------------------------------#
            try:
                batch_detections = batch_detections[0].cpu().numpy()
            except:
                return []

            # ---------------------------------------------------------#
            #   对预测框进行得分筛选
            # ---------------------------------------------------------#
            top_index = batch_detections[:, 4] * batch_detections[:, 5] > self.confidence
            top_conf = batch_detections[top_index, 4] * batch_detections[top_index, 5]
            top_label = np.array(batch_detections[top_index, -1], np.int32)
            top_bboxes = np.array(batch_detections[top_index, :4])
            top_xmin, top_ymin, top_xmax, top_ymax = np.expand_dims(top_bboxes[:, 0], -1), np.expand_dims(
                top_bboxes[:, 1], -1), np.expand_dims(top_bboxes[:, 2], -1), np.expand_dims(top_bboxes[:, 3], -1)

            top_xmin = top_xmin / fw * iw
            top_ymin = top_ymin / fh * ih
            top_xmax = top_xmax / fw * iw
            top_ymax = top_ymax / fh * ih
            boxes = np.concatenate([top_ymin, top_xmin, top_ymax, top_xmax], axis=-1)

        res = []
        for i, c in enumerate(top_label):
            predicted_class = self.class_names[c]
            score = top_conf[i]

            top, left, bottom, right = boxes[i] 
            top = top - 5
            left = left - 5
            bottom = bottom + 5
            right = right + 5

            top = max(0, np.floor(top + 0.5).astype('int32'))
            left = max(0, np.floor(left + 0.5).astype('int32'))
            bottom = min(np.shape(image)[0], np.floor(bottom + 0.5).astype('int32'))
            right = min(np.shape(image)[1], np.floor(right + 0.5).astype('int32'))

            # 画框框
            res.append((left, top, right, bottom, score, predicted_class))

        return res
    
    def get_map_txt(self, image_id, image, class_names, map_out_path):
        f = open(os.path.join(map_out_path, "detection-results/"+image_id+".txt"),"w") 
        image_shape = np.array(np.shape(image)[0:2])
        #---------------------------------------------------------#
        #   在这里将图像转换成RGB图像，防止灰度图在预测时报错。
        #   代码仅仅支持RGB图像的预测，所有其它类型的图像都会转化成RGB
        #---------------------------------------------------------#
        image       = cvtColor(image)
        #---------------------------------------------------------#
        #   给图像增加灰条，实现不失真的resize
        #   也可以直接resize进行识别
        #---------------------------------------------------------#
        image_data  = resize_image(image, (self.input_shape[1],self.input_shape[0]), self.letterbox_image)
        #---------------------------------------------------------#
        #   添加上batch_size维度
        #---------------------------------------------------------#
        image_data  = np.expand_dims(np.transpose(preprocess_input(np.array(image_data, dtype='float32')), (2, 0, 1)), 0)

        with torch.no_grad():
            images = torch.from_numpy(image_data)
            if self.cuda:
                images = images.cuda()
            #---------------------------------------------------------#
            #   将图像输入网络当中进行预测！
            #---------------------------------------------------------#
            outputs = self.net(images)
            outputs = self.bbox_util.decode_box(outputs)
            #---------------------------------------------------------#
            #   将预测框进行堆叠，然后进行非极大抑制
            #---------------------------------------------------------#
            results = self.bbox_util.non_max_suppression(torch.cat(outputs, 1), self.num_classes, self.input_shape, 
                        image_shape, self.letterbox_image, conf_thres = self.confidence, nms_thres = self.iou)
                                                    
            if results[0] is None: 
                return 

            top_label   = np.array(results[0][:, 6], dtype = 'int32')
            top_conf    = results[0][:, 4] * results[0][:, 5]
            top_boxes   = results[0][:, :4]

        for i, c in list(enumerate(top_label)):
            predicted_class = self.class_names[int(c)]
            box             = top_boxes[i]
            score           = str(top_conf[i])

            top, left, bottom, right = box
            if predicted_class not in class_names:
                continue

            f.write("%s %s %s %s %s %s\n" % (predicted_class, score[:6], str(int(left)), str(int(top)), str(int(right)),str(int(bottom))))

        f.close()
        return 
