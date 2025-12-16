/**
 * Detection visualization canvas component.
 * Displays detection results with bounding boxes and labels.
 */

import React from 'react';
import { Stage, Layer, Rect, Text, Group } from 'react-konva';
import useImage from 'use-image';
import type { Detection } from '@/types';

interface DetectionCanvasProps {
  imageUrl: string;
  detections: Detection[];
  onRemove?: (detection: Detection) => void;
  width?: number;
  height?: number;
}

export function DetectionCanvas({
  imageUrl,
  detections,
  onRemove,
  width = 640,
  height = 480,
}: DetectionCanvasProps) {
  const [img] = useImage(imageUrl);

  return (
    <div>
      <Stage width={width} height={height} className="border rounded">
        <Layer>
          {img && <Group>{img && <img src={imageUrl} width={width} height={height} />}</Group>}

          {detections.map((detection, index) => {
            const { box, label, score } = detection;
            const boxWidth = box.x2 - box.x1;
            const boxHeight = box.y2 - box.y1;

            return (
              <Group key={index}>
                {/* Bounding box */}
                <Rect
                  x={box.x1}
                  y={box.y1}
                  width={boxWidth}
                  height={boxHeight}
                  stroke="yellow"
                  strokeWidth={2}
                  onClick={() => onRemove?.(detection)}
                  onTap={() => onRemove?.(detection)}
                  listening={!!onRemove}
                />

                {/* Label background */}
                <Rect
                  x={box.x1}
                  y={box.y1 - 24}
                  width={Math.max(100, label.length * 8)}
                  height={22}
                  fill="yellow"
                  opacity={0.8}
                />

                {/* Label text */}
                <Text
                  x={box.x1 + 4}
                  y={box.y1 - 20}
                  text={`${label} ${(score * 100).toFixed(0)}%`}
                  fontSize={14}
                  fill="black"
                  fontStyle="bold"
                />
              </Group>
            );
          })}
        </Layer>
      </Stage>

      {onRemove && (
        <p className="text-sm text-gray-600 mt-2">
          Click on a detection to remove it (provide negative feedback)
        </p>
      )}
    </div>
  );
}
