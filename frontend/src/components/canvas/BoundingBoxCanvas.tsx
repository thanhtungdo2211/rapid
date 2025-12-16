/**
 * Bounding box drawing canvas component.
 * Allows users to draw bounding boxes on images.
 */

import React, { useState } from 'react';
import { Stage, Layer, Rect, Image as KonvaImage } from 'react-konva';
import useImage from 'use-image';
import type { Box } from '@/types';

interface BoundingBoxCanvasProps {
  imageUrl: string;
  onAccept: (box: Box) => void;
  width?: number;
  height?: number;
}

export function BoundingBoxCanvas({
  imageUrl,
  onAccept,
  width = 640,
  height = 480,
}: BoundingBoxCanvasProps) {
  const [img] = useImage(imageUrl);
  const [box, setBox] = useState<Box | null>(null);
  const [isDrawing, setIsDrawing] = useState(false);

  function handleMouseDown(evt: any) {
    const stage = evt.target.getStage();
    const p = stage.getPointerPosition();
    if (!p) return;

    setIsDrawing(true);
    setBox({ x: p.x, y: p.y, w: 0, h: 0 });
  }

  function handleMouseMove(evt: any) {
    if (!isDrawing || !box) return;

    const stage = evt.target.getStage();
    const p = stage.getPointerPosition();
    if (!p) return;

    setBox({
      ...box,
      w: p.x - box.x,
      h: p.y - box.y,
    });
  }

  function handleMouseUp() {
    if (!isDrawing || !box) return;

    setIsDrawing(false);

    // Only accept if box has meaningful size
    if (Math.abs(box.w) > 10 && Math.abs(box.h) > 10) {
      // Normalize box (handle negative width/height)
      const normalizedBox = {
        x: box.w < 0 ? box.x + box.w : box.x,
        y: box.h < 0 ? box.y + box.h : box.y,
        w: Math.abs(box.w),
        h: Math.abs(box.h),
      };
      onAccept(normalizedBox);
    }

    setBox(null);
  }

  return (
    <div>
      <Stage
        width={width}
        height={height}
        onMouseDown={handleMouseDown}
        onMouseMove={handleMouseMove}
        onMouseUp={handleMouseUp}
        className="border rounded cursor-crosshair"
      >
        <Layer>
          {img && <KonvaImage image={img} width={width} height={height} />}
          {box && (
            <Rect
              x={box.x}
              y={box.y}
              width={box.w}
              height={box.h}
              stroke="green"
              strokeWidth={2}
              dash={[5, 5]}
            />
          )}
        </Layer>
      </Stage>

      <p className="text-sm text-gray-600 mt-2">
        Click and drag to draw a bounding box around the object
      </p>
    </div>
  );
}
