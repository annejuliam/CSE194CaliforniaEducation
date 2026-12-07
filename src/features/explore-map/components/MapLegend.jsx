import { Box, Typography } from '@mui/material'

/** Color legend for the active map fill metric. */
export default function MapLegend({ metric }) {
  return (
    <Box
      component="aside"
      aria-label={`${metric.label} color legend`}
      sx={{
        bgcolor: 'background.paper',
        border: 1,
        borderColor: 'divider',
        borderRadius: 1.5,
        px: 1.5,
        py: 1,
        boxShadow: 1,
        maxWidth: 300,
      }}
    >
      <Typography variant="caption" sx={{ fontWeight: 700, display: 'block', mb: 0.75 }}>
        {metric.label}
      </Typography>
      <Box sx={{ display: 'flex', height: 10, borderRadius: 0.5, overflow: 'hidden', mb: 0.5 }}>
        {metric.stops.map((stop) => (
          <Box
            key={stop.label}
            title={stop.label}
            sx={{
              flex: 1,
              bgcolor: stop.color,
              border: stop.color === '#f7f7f7' ? '1px solid #ddd' : 0,
            }}
          />
        ))}
      </Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
        <Typography variant="caption" color="text.secondary">
          {metric.lowCaption}
        </Typography>
        <Typography variant="caption" color="text.secondary">
          {metric.highCaption}
        </Typography>
      </Box>
      <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mt: 0.5 }}>
        {metric.note}
      </Typography>
    </Box>
  )
}
